"""Nastaví formuláře elektrické sítě v aktuálním projektu QGIS.

Spusťte v konzoli Python v otevřeném projektu. Skript použije připojení
stávající vrstvy rozvodových skříní. Projekt se uloží běžně v QGIS.
Při zakreslování ukládejte nejprve body a skříně, pak kabely, fyzické trasy a přiřazení.
"""

from qgis.PyQt.QtCore import QVariant
from qgis.core import (
    Qgis,
    QgsAttributeEditorField,
    QgsAttributeEditorRelation,
    QgsDataSourceUri,
    QgsDefaultValue,
    QgsEditorWidgetSetup,
    QgsExpression,
    QgsField,
    QgsProject,
    QgsRelation,
    QgsVectorLayer,
)

SCHEMA = "evidence"
CABINETS = "ROZVODOVÉ SKŘÍNĚ"
NODES = "elektrina_uzly"
CABLES = "elektrina_vedeni"
LABEL = "elektrina_popisek_qgis"

ROUTES = "elektrina_trasy"
MEMBERS = "elektrina_vedeni_trasy"
AREAS = "elektrina_uzemi"
CHANGES = "elektrina_zmeny"
STATIONS = "elektrina_trafostanice"
STATION_ASSIGNMENTS = "elektrina_vedeni_ts"
METERING_TOTALS = "elektrina_vykaz_om"

LENGTH_FIELDS = {
    "dolozena_delka_m": "Doložená délka (m)",
    "delka_podklad": "Podklad doložené délky",
}
LIFECYCLE_FIELDS = {"uvedeno_dne": "Uvedeno do provozu", "vyrazeno_dne": "Vyřazeno dne"}
CABLE_REPORT_FIELDS = {
    "uzemi_fid": "Vymezené území",
    "napeti_kv": "Napěťová hladina (kV)",
    "druh_vedeni": "Druh vedení",
    **LIFECYCLE_FIELDS,
    "rok_uvedeni": "Známý rok uvedení",
    "stari_odhad": "Stáří je odhad",
    "stari_podklad": "Podklad ke stáří",
    **LENGTH_FIELDS,
    "pridani_zmena_fid": "Akce přidání",
    "odebrani_zmena_fid": "Akce odebrání",
}
REPORT_FORMS = {
    ROUTES: ("Fyzické trasy", "geom", "fid", {
        "oznaceni": "Označení trasy", "delka": "Délka z mapy (m)", **LENGTH_FIELDS,
    }),
    MEMBERS: ("Kabely na fyzických trasách", "", '"vedeni_fid","trasa_fid"', {
        "trasa_fid": "Fyzická trasa", "vedeni_fid": "Kabel", "poradi": "Pořadí úseku na kabelu",
    }),
    AREAS: ("Vymezená území", "", "fid", {
        "nazev": "Název území", "drzitel_licence": "Držitel licence",
        "evidencni_cislo": "Evidenční číslo", "id_uzemi": "ID území",
    }),
    CHANGES: ("Změny pro výkaz 12-L", "", "fid", {
        "uzemi_fid": "Vymezené území", "datum": "Datum změny", "popis": "Slovní popis změny",
        "zmena_kapacity_mwe": "Změna kapacity (MWe, se znaménkem)", "podklad": "Podklad",
    }),
    STATIONS: ("Trafostanice", "", "fid", {
        "uzemi_fid": "Vymezené území", "oznaceni": "Označení trafostanice",
        "vstupni_napeti_kv": "Vstupní napětí (kV)", "vystupni_napeti_kv": "Výstupní napětí (kV)",
        **LIFECYCLE_FIELDS,
    }),
    STATION_ASSIGNMENTS: ("Přiřazení kabelů k trafostanicím", "", "fid", {
        "vedeni_fid": "Kabel", "ts_fid": "Trafostanice",
        "platnost_od": "Platnost od", "platnost_do": "Platnost do (bez tohoto dne)",
    }),
    METERING_TOTALS: ("Počty odběrných míst k 31. 12.", "", '"uzemi_fid","rok","napeti_kv"', {
        "uzemi_fid": "Vymezené území", "rok": "Výkazový rok", "napeti_kv": "Napěťová hladina (kV)",
        "pocet_om": "Počet OM k 31. 12.", "podklad": "Podklad ke kontrole počtu",
    }),
}

NODE_TYPES = {
    "Zdroj": "zdroj",
    "Rozvodová skříň": "rozvodova_skrin",
    "Jištění": "jisteni",
    "Koncové zařízení": "koncove_zarizeni",
    "Elektroměr": "elektromer",
}
NODE_LABEL = """
    CASE "typ"
        WHEN 'zdroj' THEN 'Zdroj'
        WHEN 'rozvodova_skrin' THEN 'Rozvodová skříň'
        WHEN 'jisteni' THEN 'Jištění'
        WHEN 'koncove_zarizeni' THEN 'Koncové zařízení'
        WHEN 'elektromer' THEN 'Elektroměr'
    END || coalesce(' · ' || nullif("popis", ''), '') || ' [uzel ' || "node_id" || ']'
"""
CABLE_LABEL = """
    coalesce(nullif("oznaceni", ''), 'Kabel') || ' [fid ' || "fid" || ']'
    || ' · ' || "start_node_id" || ' → ' || "end_node_id"
"""


def find_layers(project, table):
    layers = []
    for layer in project.mapLayers().values():
        if isinstance(layer, QgsVectorLayer) and layer.providerType() == "postgres":
            uri = QgsDataSourceUri(layer.source())
            if (uri.schema(), uri.table()) == (SCHEMA, table):
                layers.append(layer)
    return layers


def network_layer(project, cabinet_uri, table, name=None, geometry="geom", key="fid"):
    layers = [
        layer for layer in find_layers(project, table)
        if QgsDataSourceUri(layer.source()).connectionInfo(False)
        == cabinet_uri.connectionInfo(False)
    ]
    if len(layers) > 1:
        raise RuntimeError(f"V projektu je více vrstev {SCHEMA}.{table} ze stejného připojení.")
    if layers:
        return layers[0], False
    uri = QgsDataSourceUri(cabinet_uri.uri(False))
    uri.setDataSource(SCHEMA, table, geometry, "", key)
    if geometry:
        uri.setWkbType(Qgis.WkbType.Point if table == NODES else Qgis.WkbType.LineString)
        uri.setSrid("3857")
    else:
        uri.setWkbType(Qgis.WkbType.NoGeometry)
        uri.setSrid("")
    layer = QgsVectorLayer(uri.uri(False), name or f"{SCHEMA}.{table}", "postgres")
    if not layer.isValid():
        raise RuntimeError(f"Vrstvu {SCHEMA}.{table} nelze načíst přes připojení skříní.")
    return layer, True


def field_index(layer, name):
    index = layer.fields().indexFromName(name)
    if index < 0:
        raise RuntimeError(f"Ve vrstvě {layer.name()} chybí sloupec {name}.")
    return index


def expression(text):
    parsed = QgsExpression(text)
    if parsed.hasParserError():
        raise RuntimeError(parsed.parserErrorString())
    return text


def set_label(layer, text):
    index = layer.fields().indexFromName(LABEL)
    if index < 0:
        index = layer.addExpressionField(expression(text), QgsField(LABEL, QVariant.String))
    else:
        layer.updateExpressionField(index, expression(text))
    layer.setDisplayExpression(f'"{LABEL}"')
    layer.setEditorWidgetSetup(index, QgsEditorWidgetSetup("Hidden", {}))


def set_widget(layer, field, kind, config):
    layer.setEditorWidgetSetup(field_index(layer, field), QgsEditorWidgetSetup(kind, config))


def value_map(layer, field, values):
    set_widget(layer, field, "ValueMap", {"map": [{label: value} for label, value in values.items()]})


def value_relation(layer, field, target, key, filter_text="", nullable=False):
    set_widget(layer, field, "ValueRelation", {
        "Layer": target.id(),
        "LayerName": target.name(),
        "LayerProviderName": target.providerType(),
        "Key": key,
        "Value": LABEL,
        "OrderByValue": True,
        "AllowNull": nullable,
        "AllowMulti": False,
        "UseCompleter": True,
        "FilterExpression": expression(filter_text) if filter_text else "",
    })


def form_fields(layer, aliases, hidden=(), readonly=(), reset_layout=False):
    form = layer.editFormConfig()
    if reset_layout:
        form.setLayout(Qgis.AttributeFormLayout.AutoGenerated)
        form.setSuppress(Qgis.AttributeFormSuppression.Off)
    for name, label in aliases.items():
        layer.setFieldAlias(field_index(layer, name), label)
    for name in hidden:
        set_widget(layer, name, "Hidden", {})
    for name in readonly:
        form.setReadOnly(field_index(layer, name), True)
    layer.setEditFormConfig(form)



def report_layer(project, cabinet_uri, table, settings):
    name, geometry, key, fields = settings
    layer, add = network_layer(project, cabinet_uri, table, name, geometry, key)
    if layer.isEditable():
        raise RuntimeError(f"Před nastavením ukončete editaci vrstvy {layer.name()}.")
    for field in fields:
        field_index(layer, field)
    return layer, add


def add_route_relation(project, route, members, route_fields):
    relation_id = "elektrina_trasa_kabely"
    relation = QgsRelation()
    relation.setId(relation_id)
    relation.setName("Přiřazené kabely")
    relation.setReferencedLayer(route.id())
    relation.setReferencingLayer(members.id())
    relation.addFieldPair("trasa_fid", "fid")
    if not relation.isValid():
        raise RuntimeError("QGIS nedokázal vytvořit relaci fyzické trasy ke kabelům.")
    manager = project.relationManager()
    if manager.relation(relation_id).isValid():
        manager.removeRelation(relation_id)
    manager.addRelation(relation)

    form = route.editFormConfig()
    form.setLayout(Qgis.AttributeFormLayout.DragAndDrop)
    form.clearTabs()
    root = form.invisibleRootContainer()
    for field in route_fields:
        form.addTab(QgsAttributeEditorField(field, field_index(route, field), root))
    editor = QgsAttributeEditorRelation(relation, root)
    editor.setLabel("Přiřazené kabely")
    form.addTab(editor)
    route.setEditFormConfig(form)


def configure_report_forms(project, layers, cables):
    for table, layer in layers.items():
        fields = REPORT_FORMS[table][3]
        hidden = ("fid",) if layer.fields().indexFromName("fid") >= 0 else ()
        form_fields(layer, fields, hidden=hidden,
                    readonly=("delka",) if table == ROUTES else (), reset_layout=True)

    for layer, label in (
        (layers[ROUTES], """ "oznaceni" || ' [trasa ' || "fid" || ']' """),
        (layers[AREAS], """ "nazev" || ' [' || "id_uzemi" || ']' """),
        (layers[STATIONS], """ "oznaceni" || ' [TS ' || "fid" || ']' """),
        (layers[CHANGES], """ to_string("datum") || ' · ' || left("popis", 85) || ' [' || "fid" || ']' """),
    ):
        set_label(layer, label)

    value_map(cables, "druh_vedeni", {"A – venkovní": "venkovni", "B – kabelové": "kabelove"})
    value_relation(cables, "uzemi_fid", layers[AREAS], "fid", nullable=True)
    for field in ("pridani_zmena_fid", "odebrani_zmena_fid"):
        value_relation(cables, field, layers[CHANGES], "fid",
                       "\"uzemi_fid\" = current_value('uzemi_fid')", nullable=True)
    for table in (CHANGES, STATIONS, METERING_TOTALS):
        value_relation(layers[table], "uzemi_fid", layers[AREAS], "fid")

    members = layers[MEMBERS]
    value_relation(members, "trasa_fid", layers[ROUTES], "fid")
    value_relation(members, "vedeni_fid", cables, "fid")
    value_relation(layers[STATION_ASSIGNMENTS], "vedeni_fid", cables, "fid")
    value_relation(layers[STATION_ASSIGNMENTS], "ts_fid", layers[STATIONS], "fid")
    add_route_relation(project, layers[ROUTES], members, REPORT_FORMS[ROUTES][3])


def configure_project(project):
    cabinet_layers = find_layers(project, CABINETS)
    if len(cabinet_layers) != 1 or not cabinet_layers[0].isValid():
        raise RuntimeError(f"Otevřete platnou vrstvu {SCHEMA}.{CABINETS} právě jednou.")
    cabinets = cabinet_layers[0]
    cabinet_uri = QgsDataSourceUri(cabinets.source())
    nodes, add_nodes = network_layer(project, cabinet_uri, NODES)
    cables, add_cables = network_layer(project, cabinet_uri, CABLES)

    for layer in (cabinets, nodes, cables):
        if layer.isEditable():
            raise RuntimeError(f"Před nastavením ukončete editaci vrstvy {layer.name()}.")
    if cabinets.fields().indexFromName("node_id") < 0:
        cabinets.reload()
        cabinets.updateFields()

    if any(cables.fields().indexFromName(name) < 0 for name in CABLE_REPORT_FIELDS):
        cables.reload()
        cables.updateFields()

    report_layers = {
        table: report_layer(project, cabinet_uri, table, settings)
        for table, settings in REPORT_FORMS.items()
    }
    for layer, required in (
        (cabinets, ("node_id", "elektrina_uzel_typ")),
        (nodes, ("fid", "node_id", "typ", "popis", "jmenovity_proud_a",
                 "skrin_node_id", "vedeni_fid", "strana_vedeni", "mereny_start_node_id", "mereny_end_node_id")),
        (cables, ("fid", "start_node_id", "end_node_id", "start_typ", "end_typ",
                  "start_skrin_node_id", "end_skrin_node_id", "oznaceni", "typ_kabelu", "popis", "delka", "jisteni",
                  *CABLE_REPORT_FIELDS)),
    ):
        for name in required:
            field_index(layer, name)

    if add_cables:
        project.addMapLayer(cables)
    if add_nodes:
        project.addMapLayer(nodes)
    for layer, add in report_layers.values():
        if add:
            project.addMapLayer(layer)

    set_label(nodes, NODE_LABEL)
    set_label(cables, CABLE_LABEL)
    form_fields(cabinets, {"node_id": "Elektrický uzel rozvodové skříně"}, hidden=("elektrina_uzel_typ",))
    value_relation(cabinets, "node_id", nodes, "node_id", '"typ" = \'rozvodova_skrin\'', nullable=True)
    cabinet_form = cabinets.editFormConfig()
    if cabinet_form.layout() == Qgis.AttributeFormLayout.DragAndDrop:
        root = cabinet_form.invisibleRootContainer()
        if not any(item.name() == "node_id" for item in root.findElements(Qgis.AttributeEditorType.Field)):
            cabinet_form.addTab(QgsAttributeEditorField("node_id", field_index(cabinets, "node_id"), root))
            cabinets.setEditFormConfig(cabinet_form)
    elif cabinet_form.layout() == Qgis.AttributeFormLayout.UiFile:
        print("Vlastní formulář skříní .ui musí obsahovat ovládací prvek node_id.")

    form_fields(nodes, {
        "node_id": "ID uzlu", "typ": "Typ uzlu", "popis": "Popis / označení uzlu",
        "jmenovity_proud_a": "Jmenovitý proud jištění (A)", "skrin_node_id": "Skříň elektroměru",
        "strana_vedeni": "Strana měřeného kabelu", "vedeni_fid": "Měřený kabel",
    }, hidden=("fid", "mereny_start_node_id", "mereny_end_node_id"),
        readonly=("node_id",), reset_layout=True)
    value_map(nodes, "typ", NODE_TYPES)
    value_map(nodes, "strana_vedeni", {"Vývod ze skříně": "zacatek", "Přívod do skříně": "konec"})
    cabinet_match = (
        f"attribute(get_feature('{cabinets.id()}', 'node_id', \"node_id\"), 'fid') IS NOT NULL"
    )
    value_relation(
        nodes, "skrin_node_id", nodes, "node_id",
        f"\"typ\" = 'rozvodova_skrin' AND {cabinet_match}", nullable=True,
    )
    value_relation(nodes, "vedeni_fid", cables, "fid", """
        CASE current_value('strana_vedeni')
            WHEN 'zacatek' THEN "start_skrin_node_id" = current_value('skrin_node_id')
            WHEN 'konec' THEN "end_skrin_node_id" = current_value('skrin_node_id')
            ELSE false
        END
    """, nullable=True)

    form_fields(cables, {
        "oznaceni": "Označení kabelu", "typ_kabelu": "Typ kabelu", "popis": "Popis kabelu",
        "start_node_id": "Od uzlu", "end_node_id": "Do uzlu",
        "start_typ": "Typ uzlu od", "end_typ": "Typ uzlu do",
        "delka": "Délka kabelu z mapy (m)", "jisteni": "Odvozené jištění",
        **CABLE_REPORT_FIELDS,
    }, hidden=("fid", "start_skrin_node_id", "end_skrin_node_id"),
        readonly=("delka", "jisteni"), reset_layout=True)
    valid_cabinet = f"(\"typ\" <> 'rozvodova_skrin' OR {cabinet_match})"
    value_relation(cables, "start_node_id", nodes, "node_id",
                   f"\"typ\" IN ('zdroj', 'rozvodova_skrin', 'jisteni') AND {valid_cabinet}")
    value_relation(cables, "end_node_id", nodes, "node_id", f"""
        "typ" IN ('rozvodova_skrin', 'koncove_zarizeni', 'jisteni') AND {valid_cabinet}
        AND ("typ" <> 'koncove_zarizeni' OR
             coalesce(attribute(get_feature('{nodes.id()}', 'node_id', current_value('start_node_id')),
                                'typ'), '') <> 'zdroj')
        AND "node_id" <> coalesce(current_value('start_node_id'), 0)
    """)
    for side, allowed_types in (
        ("start", {"zdroj", "rozvodova_skrin", "jisteni"}),
        ("end", {"rozvodova_skrin", "jisteni", "koncove_zarizeni"}),
    ):
        type_field = f"{side}_typ"
        value_map(cables, type_field, {label: value for label, value in NODE_TYPES.items() if value in allowed_types})
        expected_type = expression(f"attribute(get_feature('{nodes.id()}', 'node_id', \"{side}_node_id\"), 'typ')")
        cables.setDefaultValueDefinition(field_index(cables, type_field), QgsDefaultValue(expected_type, True))
        cables.setConstraintExpression(
            field_index(cables, type_field),
            expression(f'"{type_field}" = {expected_type}'),
            "Typ konce musí odpovídat vybranému uzlu.",
        )
    value_relation(cables, "jisteni", nodes, "node_id", '"typ" = \'jisteni\'', nullable=True)

    configure_report_forms(project, {table: layer for table, (layer, _) in report_layers.items()}, cables)
    project.setDirty(True)
    print("Formuláře elektrické sítě jsou nastavené v projektu. Uložte projekt z QGIS.")


configure_project(QgsProject.instance())

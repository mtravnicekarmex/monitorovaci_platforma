from pathlib import Path
from types import SimpleNamespace

import pytest

from services.api.services.dashboard_auth import AuthorizationError
from services.api.services.map_layers import (
    DEFAULT_MAP_LAYER_SEEDS,
    _load_layer_filter_options,
    _normalize_requested_filters,
    _prepare_record_values,
    load_map_feature_document_file,
    load_map_feature_image_file,
    load_requested_map_features,
    load_requested_map_filter_options,
    list_map_layers_admin,
    list_map_layer_catalog,
    map_layer_record_to_config,
    user_can_access_map_context,
    user_can_access_map_layer,
)
from services.api.services.device_map import BUDOVY_MAP_LAYER, MISTNOSTI_MAP_LAYER, VODOMERY_MAP_LAYER


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_default_map_layer_seeds_cover_initial_map_layers():
    seed_ids = [seed["layer_id"] for seed in DEFAULT_MAP_LAYER_SEEDS]

    assert seed_ids == ["budovy", "mistnosti", "vodomery", "revize_terminy_zarizeni"]
    vodomery_seed = next(seed for seed in DEFAULT_MAP_LAYER_SEEDS if seed["layer_id"] == "vodomery")
    mistnosti_seed = next(seed for seed in DEFAULT_MAP_LAYER_SEEDS if seed["layer_id"] == "mistnosti")
    revize_seed = next(seed for seed in DEFAULT_MAP_LAYER_SEEDS if seed["layer_id"] == "revize_terminy_zarizeni")
    assert vodomery_seed["map_context"] == "evidence"
    assert vodomery_seed["layer_kind"] == "device"
    assert vodomery_seed["device_section_key"] == "vodomery"
    assert vodomery_seed["restrict_to_allowed_devices"] is True
    assert vodomery_seed["map_enabled"] is True
    assert vodomery_seed["map_labels_default_visible"] is True
    assert vodomery_seed["sync_mistnosti_filters"] is True
    assert vodomery_seed["show_photo"] is True
    assert mistnosti_seed["map_label_columns"] == ["mistnost"]
    assert mistnosti_seed["map_labels_default_visible"] is True
    assert mistnosti_seed["sync_mistnosti_filters"] is False
    assert revize_seed["map_context"] == "revize"
    assert revize_seed["source_schema"] == "revize"
    assert revize_seed["source_table"] == "v_mapa_terminy_zarizeni"
    assert "stav_terminu" in revize_seed["filter_columns"]
    assert "servisni_smlouva" not in revize_seed["property_columns"]
    assert "revize_soubor" not in revize_seed["property_columns"]
    assert "servisni_smlouva" not in revize_seed["popup_columns"]
    assert "revize_soubor" not in revize_seed["popup_columns"]
    assert revize_seed["document_columns"] == {
        "revize_soubor": "Zobrazit revizi",
        "servisni_smlouva": "Zobrazit servisni smlouvu",
    }
    assert revize_seed["property_labels"]["servisni_smlouva"] == "Servisni smlouva"
    assert revize_seed["property_labels"]["revize_soubor"] == "Soubor revize"


def test_map_layer_record_to_config_preserves_runtime_metadata():
    record = {
        "layer_id": "test",
        "title": "Test",
        "layer_kind": "device",
        "map_context": "revize",
        "source_schema": "evidence",
        "source_table": "TEST",
        "geometry_column": "geom",
        "identifier_column": "identifikace",
        "source_srid": 3857,
        "target_srid": 4326,
        "property_columns": ["identifikace", "budova"],
        "property_aliases": {"budova": "evidence_budova"},
        "property_labels": {"evidence_budova": "Budova evidence"},
        "filter_columns": ["budova"],
        "map_label_columns": ["display_name"],
        "popup_columns": ["identifikace"],
        "document_columns": {"revize_soubor": "Zobrazit revizi"},
        "style": {"color": "#111111", "fillOpacity": 0.4},
        "device_section_key": "vodomery",
        "restrict_to_allowed_devices": True,
        "map_enabled": True,
        "default_visible": False,
        "map_labels_default_visible": False,
        "sync_mistnosti_filters": True,
        "show_photo": True,
        "draw_order": 50,
    }

    config = map_layer_record_to_config(record)

    assert config.layer_id == "test"
    assert config.layer_kind == "device"
    assert config.map_context == "revize"
    assert config.device_section_key == "vodomery"
    assert config.property_aliases["budova"] == "evidence_budova"
    assert config.property_labels["evidence_budova"] == "Budova evidence"
    assert config.filter_columns == ("budova",)
    assert config.map_label_columns == ("display_name",)
    assert config.popup_columns == ("identifikace",)
    assert config.document_columns == {"revize_soubor": "Zobrazit revizi"}
    assert config.style["color"] == "#111111"
    assert config.default_visible is False
    assert config.map_labels_default_visible is False
    assert config.sync_mistnosti_filters is True
    assert config.show_photo is True
    assert config.draw_order == 50


def test_prepare_record_values_adds_conditional_style_property_column(monkeypatch):
    monkeypatch.setattr(
        "services.api.services.map_layers._table_columns",
        lambda _schema, _table: {"geom", "id", "name", "bez_vody"},
    )

    values = _prepare_record_values(
        layer_id="potrubi",
        title="Potrubi",
        layer_kind="context",
        source_schema="evidence",
        source_table="POTRUBI",
        geometry_column="geom",
        identifier_column="id",
        source_srid=3857,
        target_srid=4326,
        property_columns=["id", "name"],
        property_aliases={},
        property_labels={},
        filter_columns=[],
        map_label_columns=["name", "name", ""],
        popup_columns=["id", "name"],
        style={
            "color": "#2563eb",
            "conditionalStyle": {
                "property": "bez_vody",
                "operator": "equals",
                "value": True,
                "match": {"color": "#dc2626"},
            },
        },
        device_section_key=None,
        restrict_to_allowed_devices=False,
        map_enabled=True,
        default_visible=True,
        show_photo=False,
        is_active=True,
        draw_order=100,
    )

    assert values["property_columns"] == ["id", "name", "bez_vody"]
    assert values["map_label_columns"] == ["name"]


def test_prepare_record_values_adds_filter_columns_to_feature_properties(monkeypatch):
    monkeypatch.setattr(
        "services.api.services.map_layers._table_columns",
        lambda _schema, _table: {"geom", "id", "name", "budova", "patro"},
    )

    values = _prepare_record_values(
        layer_id="pronajem",
        title="Pronajem",
        layer_kind="context",
        source_schema="evidence",
        source_table="MISTNOSTI",
        geometry_column="geom",
        identifier_column="id",
        source_srid=3857,
        target_srid=4326,
        property_columns=["id", "name", "budova"],
        property_aliases={},
        property_labels={},
        filter_columns=["budova", "patro"],
        map_label_columns=[],
        popup_columns=["name"],
        style={"color": "#2563eb"},
        device_section_key=None,
        restrict_to_allowed_devices=False,
        map_enabled=True,
        default_visible=True,
        show_photo=False,
        is_active=True,
        draw_order=100,
    )

    assert values["property_columns"] == ["id", "name", "budova", "patro"]
    assert values["filter_columns"] == ["budova", "patro"]


def test_prepare_record_values_adds_multiple_conditional_style_property_columns(monkeypatch):
    monkeypatch.setattr(
        "services.api.services.map_layers._table_columns",
        lambda _schema, _table: {"geom", "id", "name", "stav", "priorita"},
    )

    values = _prepare_record_values(
        layer_id="potrubi",
        title="Potrubi",
        layer_kind="context",
        source_schema="evidence",
        source_table="POTRUBI",
        geometry_column="geom",
        identifier_column="id",
        source_srid=3857,
        target_srid=4326,
        property_columns=["id", "name"],
        property_aliases={},
        property_labels={},
        filter_columns=[],
        popup_columns=["id", "name"],
        style={
            "color": "#2563eb",
            "conditionalStyle": {
                "rules": [
                    {"property": "stav", "operator": "equals", "value": "bez_vody", "style": {"color": "#dc2626"}},
                    {"property": "stav", "operator": "equals", "value": "tece", "style": {"color": "#16a34a"}},
                    {"property": "priorita", "operator": "equals", "value": 1, "style": {"weight": 5}},
                ],
            },
        },
        device_section_key=None,
        restrict_to_allowed_devices=False,
        map_enabled=True,
        default_visible=True,
        show_photo=False,
        is_active=True,
        draw_order=100,
    )

    assert values["property_columns"] == ["id", "name", "stav", "priorita"]


def test_prepare_record_values_adds_compound_conditional_style_property_columns(monkeypatch):
    monkeypatch.setattr(
        "services.api.services.map_layers._table_columns",
        lambda _schema, _table: {"geom", "id", "teplota", "stav_prutoku", "priorita"},
    )

    values = _prepare_record_values(
        layer_id="potrubi",
        title="Potrubi",
        layer_kind="context",
        source_schema="evidence",
        source_table="POTRUBI",
        geometry_column="geom",
        identifier_column="id",
        source_srid=3857,
        target_srid=4326,
        property_columns=["id"],
        property_aliases={},
        property_labels={},
        filter_columns=[],
        popup_columns=["id"],
        style={
            "color": "#94a3b8",
            "conditionalStyle": {
                "rules": [
                    {
                        "all": [
                            {"property": "teplota", "operator": "equals", "value": "studena"},
                            {"property": "stav_prutoku", "operator": "equals", "value": "tece"},
                        ],
                        "style": {"color": "#2563eb", "weight": 5},
                    },
                    {
                        "any": [
                            {"property": "stav_prutoku", "operator": "equals", "value": "netece"},
                            {"property": "priorita", "operator": "equals", "value": 1},
                        ],
                        "style": {"color": "#dc2626", "weight": 5},
                    },
                ],
            },
        },
        device_section_key=None,
        restrict_to_allowed_devices=False,
        map_enabled=True,
        default_visible=True,
        show_photo=False,
        is_active=True,
        draw_order=100,
    )

    assert values["property_columns"] == ["id", "teplota", "stav_prutoku", "priorita"]


def test_list_map_layers_admin_requires_admin():
    current_user = SimpleNamespace(is_admin=False)

    with pytest.raises(AuthorizationError):
        list_map_layers_admin(current_user)


def test_user_can_access_device_layer_only_with_section_and_devices():
    allowed_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=("mapove_podklady", "vodomery"),
        allowed_devices=("V-1",),
    )
    no_devices_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=("mapove_podklady", "vodomery"),
        allowed_devices=(),
    )
    wrong_section_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=("mapove_podklady", "plynomery"),
        allowed_devices=("V-1",),
    )
    no_map_context_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=("vodomery",),
        allowed_devices=("V-1",),
    )

    assert user_can_access_map_layer(allowed_user, VODOMERY_MAP_LAYER) is True
    assert user_can_access_map_layer(no_devices_user, VODOMERY_MAP_LAYER) is False
    assert user_can_access_map_layer(wrong_section_user, VODOMERY_MAP_LAYER) is False
    assert user_can_access_map_layer(wrong_section_user, BUDOVY_MAP_LAYER) is True
    assert user_can_access_map_layer(no_map_context_user, BUDOVY_MAP_LAYER) is False


def test_user_can_access_map_context_requires_matching_section():
    admin_user = SimpleNamespace(is_admin=True, allowed_sections=(), allowed_devices=())
    revize_user = SimpleNamespace(is_admin=False, allowed_sections=("revize",), allowed_devices=())
    pronajem_user = SimpleNamespace(is_admin=False, allowed_sections=("pronajem",), allowed_devices=())
    evidence_user = SimpleNamespace(is_admin=False, allowed_sections=("mapove_podklady",), allowed_devices=())
    unrelated_user = SimpleNamespace(is_admin=False, allowed_sections=("vodomery",), allowed_devices=("V-1",))

    assert user_can_access_map_context(admin_user, "revize") is True
    assert user_can_access_map_context(revize_user, "revize") is True
    assert user_can_access_map_context(evidence_user, "revize") is False
    assert user_can_access_map_context(pronajem_user, "pronajem") is True
    assert user_can_access_map_context(revize_user, "pronajem") is False
    assert user_can_access_map_context(evidence_user, "evidence") is True
    assert user_can_access_map_context(revize_user, "evidence") is False
    assert user_can_access_map_context(revize_user, "shared") is True
    assert user_can_access_map_context(pronajem_user, "shared") is True
    assert user_can_access_map_context(unrelated_user, "shared") is False


def test_map_context_migration_replaces_constraint_and_allows_pronajem():
    script = (PROJECT_ROOT / "scripts" / "postgres_dashboard_map_contexts.sql").read_text(encoding="utf-8")
    db_init = (PROJECT_ROOT / "moduly" / "apps" / "dashboard" / "database" / "db_init.py").read_text(encoding="utf-8")

    expected_check = "CHECK (map_context IN ('evidence', 'revize', 'pronajem', 'shared'))"
    assert "DROP CONSTRAINT IF EXISTS map_layers_map_context_check" in script
    assert expected_check in script
    for map_context in ("evidence", "revize", "pronajem", "shared"):
        assert map_context in db_init
    assert "DROP CONSTRAINT IF EXISTS map_layers_map_context_check" in db_init


def test_map_layer_catalog_filters_unavailable_device_layers(monkeypatch):
    restricted_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=(),
        allowed_devices=(),
    )
    allowed_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=("mapove_podklady", "vodomery"),
        allowed_devices=("V-1",),
    )
    monkeypatch.setattr(
        "services.api.services.map_layers.list_enabled_map_layer_configs",
        lambda _layer_ids=None, **_kwargs: [BUDOVY_MAP_LAYER, VODOMERY_MAP_LAYER],
    )

    restricted_catalog = list_map_layer_catalog(restricted_user)
    allowed_catalog = list_map_layer_catalog(allowed_user)

    assert [layer["layer_id"] for layer in restricted_catalog] == []
    assert [layer["layer_id"] for layer in allowed_catalog] == [
        "budovy",
        "vodomery",
    ]
    vodomery_catalog = next(layer for layer in allowed_catalog if layer["layer_id"] == "vodomery")
    budova_filter = next(field for field in vodomery_catalog["filter_fields"] if field["key"] == "budova")
    assert budova_filter["property_key"] == "evidence_budova"
    assert budova_filter["label"] == "Evidence budova"
    assert vodomery_catalog["property_labels"]["evidence_budova"] == "Evidence budova"


def test_normalize_requested_filters_accepts_source_column_and_property_alias():
    normalized = _normalize_requested_filters(
        MISTNOSTI_MAP_LAYER,
        {
            "budova": ["F", "F", ""],
            "najemce": ["Vyroba"],
        },
    )

    assert normalized == {
        "budova": ("F",),
        "n\u00e1jemce": ("Vyroba",),
    }


def test_normalize_requested_filters_rejects_unknown_filter():
    with pytest.raises(ValueError):
        _normalize_requested_filters(MISTNOSTI_MAP_LAYER, {"unknown": ["x"]})


def test_load_requested_map_filter_options_passes_filters_to_layer_loader(monkeypatch):
    current_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=("mapove_podklady",),
        allowed_devices=(),
    )
    captured: dict[str, object] = {}

    monkeypatch.setattr(
        "services.api.services.map_layers.list_enabled_map_layer_configs",
        lambda _layer_ids=None, **_kwargs: [MISTNOSTI_MAP_LAYER],
    )

    def fake_load_layer_filter_options(user_context, config, filters):
        captured["user_context"] = user_context
        captured["config"] = config
        captured["filters"] = filters
        return {
            "layer_id": config.layer_id,
            "options": {"budova": ["F"], "patro": ["1.NP"]},
        }

    monkeypatch.setattr(
        "services.api.services.map_layers._load_layer_filter_options",
        fake_load_layer_filter_options,
    )

    response = load_requested_map_filter_options(
        current_user,
        [{"layer_id": "mistnosti", "filters": {"budova": ["F"], "patro": ["1.NP"]}}],
    )

    assert captured["user_context"] is current_user
    assert captured["config"] is MISTNOSTI_MAP_LAYER
    assert captured["filters"] == {"budova": ["F"], "patro": ["1.NP"]}
    assert response == {
        "layers": [
            {
                "layer_id": "mistnosti",
                "options": {"budova": ["F"], "patro": ["1.NP"]},
            }
        ]
    }


def test_load_requested_map_filter_options_rejects_unavailable_device_layer(monkeypatch):
    current_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=(),
        allowed_devices=(),
    )
    monkeypatch.setattr(
        "services.api.services.map_layers.list_enabled_map_layer_configs",
        lambda _layer_ids=None, **_kwargs: [VODOMERY_MAP_LAYER],
    )

    with pytest.raises(AuthorizationError):
        load_requested_map_filter_options(current_user, [{"layer_id": "vodomery", "filters": {}}])


def test_load_requested_map_features_rejects_unavailable_device_layer(monkeypatch):
    current_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=(),
        allowed_devices=(),
    )
    monkeypatch.setattr(
        "services.api.services.map_layers.list_enabled_map_layer_configs",
        lambda _layer_ids=None, **_kwargs: [VODOMERY_MAP_LAYER],
    )

    with pytest.raises(AuthorizationError):
        load_requested_map_features(
            current_user,
            [{"layer_id": "vodomery", "filters": {}}],
        )


def test_load_layer_filter_options_returns_source_filter_keys_when_no_allowed_devices(monkeypatch):
    current_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=("vodomery",),
        allowed_devices=(),
    )
    required_columns = {
        VODOMERY_MAP_LAYER.geometry_column,
        VODOMERY_MAP_LAYER.identifier_column,
        *VODOMERY_MAP_LAYER.filter_columns,
    }
    monkeypatch.setattr(
        "services.api.services.map_layers._table_columns",
        lambda _schema, _table: required_columns,
    )

    response = _load_layer_filter_options(current_user, VODOMERY_MAP_LAYER, {})

    assert response == {
        "layer_id": "vodomery",
        "options": {
            "budova": [],
            "patro": [],
            "mistnost_id": [],
            "identifikace": [],
        },
    }


def test_map_filter_queries_restrict_options_to_assigned_devices(monkeypatch):
    captured_params = []
    captured_statements = []

    class _Result:
        def all(self):
            return []

    class _Session:
        def execute(self, statement, params):
            captured_statements.append(str(statement))
            captured_params.append(params)
            return _Result()

        def close(self):
            pass

    current_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=("mapove_podklady", "vodomery"),
        allowed_devices=("V-1",),
    )
    required_columns = {
        VODOMERY_MAP_LAYER.geometry_column,
        VODOMERY_MAP_LAYER.identifier_column,
        *VODOMERY_MAP_LAYER.filter_columns,
    }
    monkeypatch.setattr(
        "services.api.services.map_layers._table_columns",
        lambda _schema, _table: required_columns,
    )
    monkeypatch.setattr(
        "services.api.services.map_layers.get_session_pg",
        lambda: _Session(),
    )

    response = _load_layer_filter_options(
        current_user,
        VODOMERY_MAP_LAYER,
        {"identifikace": ["V-2"]},
    )

    assert len(captured_params) == len(VODOMERY_MAP_LAYER.filter_columns)
    assert captured_statements
    assert all("AND NOT ST_IsEmpty(ST_CurveToLine(ST_SetSRID(t.\"geom\", 3857)))" in statement for statement in captured_statements)
    assert all(params["identifiers"] == ("V-1",) for params in captured_params)
    assert any(params.get("filter_0") == ("V-2",) for params in captured_params)
    assert response["layer_id"] == "vodomery"


def test_load_map_feature_image_file_rejects_device_outside_allowed_identifiers(monkeypatch):
    current_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=("mapove_podklady", "vodomery"),
        allowed_devices=("V-1",),
    )
    monkeypatch.setattr(
        "services.api.services.map_layers.get_enabled_map_layer_config",
        lambda _layer_id, **_kwargs: VODOMERY_MAP_LAYER,
    )

    with pytest.raises(AuthorizationError):
        load_map_feature_image_file(current_user, layer_id="vodomery", identifier="V-2")


def test_load_map_feature_image_file_resolves_allowed_device(monkeypatch, tmp_path):
    current_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=("mapove_podklady", "vodomery"),
        allowed_devices=("V-1",),
    )
    image_path = tmp_path / "device.jpg"
    image_path.write_bytes(b"image-bytes")
    captured: dict[str, object] = {}
    monkeypatch.setattr(
        "services.api.services.map_layers.get_enabled_map_layer_config",
        lambda _layer_id, **_kwargs: VODOMERY_MAP_LAYER,
    )

    def fake_resolve_map_feature_image_file(config, identifier):
        captured["config"] = config
        captured["identifier"] = identifier
        return SimpleNamespace(path=image_path, media_type="image/jpeg")

    monkeypatch.setattr(
        "services.api.services.map_layers.resolve_map_feature_image_file",
        fake_resolve_map_feature_image_file,
    )

    response = load_map_feature_image_file(current_user, layer_id="vodomery", identifier="V-1")

    assert captured == {"config": VODOMERY_MAP_LAYER, "identifier": "V-1"}
    assert response.path == image_path
    assert response.media_type == "image/jpeg"


def test_load_map_feature_document_file_rejects_device_outside_allowed_identifiers(monkeypatch):
    current_user = SimpleNamespace(
        is_admin=False,
        allowed_sections=("mapove_podklady", "vodomery"),
        allowed_devices=("V-1",),
    )
    config = VODOMERY_MAP_LAYER
    monkeypatch.setattr(
        "services.api.services.map_layers.get_enabled_map_layer_config",
        lambda _layer_id, **_kwargs: config,
    )

    with pytest.raises(AuthorizationError):
        load_map_feature_document_file(
            current_user,
            layer_id="vodomery",
            identifier="V-2",
            document_key="revize_soubor",
        )


def test_load_map_feature_document_file_resolves_allowed_layer(monkeypatch, tmp_path):
    current_user = SimpleNamespace(
        is_admin=True,
        allowed_sections=(),
        allowed_devices=(),
    )
    document_path = tmp_path / "revize.pdf"
    document_path.write_bytes(b"%PDF-1.7")
    config = VODOMERY_MAP_LAYER
    captured: dict[str, object] = {}
    monkeypatch.setattr(
        "services.api.services.map_layers.get_enabled_map_layer_config",
        lambda _layer_id, **_kwargs: config,
    )

    def fake_resolve_map_feature_document_file(config_arg, identifier, document_key):
        captured["config"] = config_arg
        captured["identifier"] = identifier
        captured["document_key"] = document_key
        return SimpleNamespace(path=document_path, media_type="application/pdf")

    monkeypatch.setattr(
        "services.api.services.map_layers.resolve_map_feature_document_file",
        fake_resolve_map_feature_document_file,
    )

    response = load_map_feature_document_file(
        current_user,
        layer_id="vodomery",
        identifier="V-1",
        document_key="revize_soubor",
    )

    assert captured == {
        "config": config,
        "identifier": "V-1",
        "document_key": "revize_soubor",
    }
    assert response.path == document_path
    assert response.media_type == "application/pdf"

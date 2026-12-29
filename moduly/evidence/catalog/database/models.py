"""Static SQLAlchemy 2.0 mappings of existing postgres evidence tables.

Initially generated from the read-only 2026-10-20 catalog snapshot, with later
table additions kept in sync with the live catalog. Importing this module does
not create or alter database objects.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from geoalchemy2 import Geometry
from geoalchemy2.elements import WKBElement
from sqlalchemy import (
    BigInteger, Boolean, CheckConstraint, Computed, Date, DateTime, FetchedValue, Float, ForeignKey, ForeignKeyConstraint,
    Identity, Index, Integer, Numeric, REAL, PrimaryKeyConstraint, SmallInteger, String, Text, Unicode, UniqueConstraint, literal_column, text,
)
from sqlalchemy.dialects.postgresql import ARRAY, DOUBLE_PRECISION, JSONB, ExcludeConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column, relationship


ROOM_CODE_EXPRESSION = 'evidence.kod_mistnosti(budova, "místnost")'
PIPE_LENGTH_EXPRESSION = "postgis.st_length(postgis.st_transform(geom, 4326)::postgis.geography)"


ELEKTRINA_DOKLAD_DELKY_CHECK = (
    "(dolozena_delka_m IS NULL AND delka_podklad IS NULL) OR"
    " (dolozena_delka_m IS NOT NULL AND dolozena_delka_m > 0"
    " AND dolozena_delka_m <> 'NaN'::numeric AND nullif(btrim(delka_podklad), '') IS NOT NULL)"
)


def _physical_room_fk(room_column="místnost"):
    return ForeignKeyConstraint(
        ["budova", room_column], ["evidence.MÍSTNOSTI.budova", "evidence.MÍSTNOSTI.místnost"],
        name="fyzicka_mistnost_fk", onupdate="CASCADE",
    )


def _pending_room_fk():
    return ForeignKeyConstraint(
        ["budova", "místnost", "mistnost_id"],
        ["evidence.MÍSTNOSTI.budova", "evidence.MÍSTNOSTI.místnost", "evidence.MÍSTNOSTI.mistnost_id"],
        name="umisteni_mistnosti_fk", onupdate="CASCADE",
    )


class Base(DeclarativeBase):
    pass



class EvidenceZdrojeTepla(Base):
    __tablename__ = 'ZDROJE_TEPLA'
    __table_args__ = (
        ForeignKeyConstraint(['budova'], ['evidence.BUDOVY.budova'], ondelete='SET NULL', onupdate='CASCADE'),
        {'schema': 'evidence'},
    )
    zdroj_tepla_id: Mapped[str] = mapped_column(Text, primary_key=True, nullable=False)
    nazev: Mapped[str] = mapped_column(Text, nullable=False)
    popis: Mapped[str | None] = mapped_column(Text, nullable=True)
    budova: Mapped[str | None] = mapped_column(Text, nullable=True)
    aktivni: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))
    bez_tepla: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))


class EvidenceChladivoveOkruhy(Base):
    __tablename__ = 'CHLADIVOVE_OKRUHY'
    # AFTER STATEMENT triggers can update the row after INSERT ... RETURNING.
    __mapper_args__ = {'eager_defaults': False}
    __table_args__ = (
        ForeignKeyConstraint(['budova'], ['evidence.BUDOVY.budova'], onupdate='CASCADE', ondelete='SET NULL'),
        {'schema': 'evidence'},
    )
    chladivovy_okruh_id: Mapped[str] = mapped_column(Text, primary_key=True)
    nazev: Mapped[str] = mapped_column(Text)
    popis: Mapped[str | None] = mapped_column(Text)
    budova: Mapped[str | None] = mapped_column(String(10))
    bez_chladu: Mapped[bool | None] = mapped_column(Boolean, server_default=FetchedValue(), server_onupdate=FetchedValue())


class EvidenceChladivoveUzly(Base):
    __tablename__ = 'chladivove_uzly'
    __table_args__ = (
        _pending_room_fk(),
        ForeignKeyConstraint(['chladivovy_okruh_id'], ['evidence.CHLADIVOVE_OKRUHY.chladivovy_okruh_id'], onupdate='CASCADE'),
        UniqueConstraint('node_id'),
        UniqueConstraint('chladivovy_okruh_id', 'node_id'),
        Index('chladivove_uzly_geom_idx', 'geom', postgresql_using='gist'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    node_id: Mapped[int] = mapped_column(BigInteger, server_default=text("nextval('evidence.chladivove_uzly_node_id_seq'::regclass)"))
    chladivovy_okruh_id: Mapped[str] = mapped_column(Text)
    typ: Mapped[str] = mapped_column(Text)
    otevreno: Mapped[bool] = mapped_column(Boolean, server_default=text('true'))
    popis: Mapped[str | None] = mapped_column(Text)
    budova: Mapped[str | None] = mapped_column(String)
    patro: Mapped[str | None] = mapped_column(String)
    mistnost: Mapped[str | None] = mapped_column('místnost', String)
    mistnost_id: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue())
    geom: Mapped[WKBElement | None] = mapped_column(Geometry('POINT', srid=3857, spatial_index=False))


class EvidenceChladivovePotrubi(Base):
    __tablename__ = 'chladivove_potrubi'
    __mapper_args__ = {'eager_defaults': False}
    __table_args__ = (
        _pending_room_fk(),
        ForeignKeyConstraint(['chladivovy_okruh_id'], ['evidence.CHLADIVOVE_OKRUHY.chladivovy_okruh_id'], onupdate='CASCADE'),
        ForeignKeyConstraint(['chladivovy_okruh_id','start_node_id'],
                             ['evidence.chladivove_uzly.chladivovy_okruh_id','evidence.chladivove_uzly.node_id'],
                             deferrable=True, initially='DEFERRED'),
        ForeignKeyConstraint(['chladivovy_okruh_id','end_node_id'],
                             ['evidence.chladivove_uzly.chladivovy_okruh_id','evidence.chladivove_uzly.node_id'],
                             deferrable=True, initially='DEFERRED'),
        UniqueConstraint('edge_id'),
        CheckConstraint('start_node_id <> end_node_id', name='chladivove_potrubi_check'),
        CheckConstraint('smer IN (-1, 1)', name='chladivove_potrubi_smer_check'),
        Index('chladivove_potrubi_start_idx', 'chladivovy_okruh_id', 'start_node_id'),
        Index('chladivove_potrubi_end_idx', 'chladivovy_okruh_id', 'end_node_id'),
        Index('chladivove_potrubi_geom_idx', 'geom', postgresql_using='gist'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    edge_id: Mapped[int] = mapped_column(BigInteger, server_default=text("nextval('evidence.chladivove_potrubi_edge_id_seq'::regclass)"))
    chladivovy_okruh_id: Mapped[str] = mapped_column(Text)
    start_node_id: Mapped[int | None] = mapped_column(BigInteger, server_default=FetchedValue(), server_onupdate=FetchedValue())
    end_node_id: Mapped[int | None] = mapped_column(BigInteger, server_default=FetchedValue(), server_onupdate=FetchedValue())
    vetev: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue())
    otevreno: Mapped[bool] = mapped_column(Boolean, server_default=text('true'))
    dn: Mapped[int | None] = mapped_column('DN', Integer)
    material: Mapped[str | None] = mapped_column('materiál', Text)
    popis: Mapped[str | None] = mapped_column(Text)
    budova: Mapped[str | None] = mapped_column(String)
    patro: Mapped[str | None] = mapped_column(String)
    mistnost: Mapped[str | None] = mapped_column('místnost', String)
    mistnost_id: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue())
    bez_chladu: Mapped[bool | None] = mapped_column(Boolean, server_default=FetchedValue(), server_onupdate=FetchedValue())
    geom: Mapped[WKBElement | None] = mapped_column(Geometry('MULTILINESTRING', srid=3857, spatial_index=False))
    smer: Mapped[int | None] = mapped_column(BigInteger, server_default=FetchedValue(), server_onupdate=FetchedValue())


class EvidenceVzt(Base):
    __tablename__ = 'VZT'
    __mapper_args__ = {'eager_defaults': False}
    __table_args__ = (
        ForeignKeyConstraint(['node_id_privod_zvenku'], ['evidence.vzt_rozvody_uzly.node_id']),
        ForeignKeyConstraint(['node_id_vyfuk_ven'], ['evidence.vzt_rozvody_uzly.node_id']),
        ForeignKeyConstraint(['node_id_vystup_do_prostoru'], ['evidence.vzt_rozvody_uzly.node_id']),
        ForeignKeyConstraint(['node_id_zpatecka_z_prostoru'], ['evidence.vzt_rozvody_uzly.node_id']),
        ForeignKeyConstraint(['chladivovy_okruh_id'], ['evidence.CHLADIVOVE_OKRUHY.chladivovy_okruh_id'], onupdate='CASCADE'),
        ForeignKeyConstraint(['chladivovy_okruh_id','node_id_privod_chladivo'],
                             ['evidence.chladivove_uzly.chladivovy_okruh_id','evidence.chladivove_uzly.node_id']),
        ForeignKeyConstraint(['chladivovy_okruh_id','node_id_zpatecka_chladivo'],
                             ['evidence.chladivove_uzly.chladivovy_okruh_id','evidence.chladivove_uzly.node_id']),
        CheckConstraint('chladivovy_okruh_id IS NOT NULL OR (node_id_privod_chladivo IS NULL AND '
                        'node_id_zpatecka_chladivo IS NULL AND bez_chladu IS NULL)', name='vzt_chlazeni_okruh'),
        CheckConstraint('node_id_privod_chladivo <> node_id_zpatecka_chladivo', name='vzt_chlazeni_ruzne_uzly'),
        Index('vzt_chladivo_privod_idx', 'chladivovy_okruh_id', 'node_id_privod_chladivo'),
        Index('vzt_chladivo_zpatecka_idx', 'chladivovy_okruh_id', 'node_id_zpatecka_chladivo'),
        ForeignKeyConstraint(['node_id_privod'], ['evidence.topeni_uzly.node_id']),
        ForeignKeyConstraint(['node_id_zpatecka'], ['evidence.topeni_uzly.node_id']),
        ForeignKeyConstraint(['topny_okruh'], ['evidence.TOPNE_OKRUHY.topny_okruh']),
        _physical_room_fk(),
        CheckConstraint(
            "(zpusob_ohrevu = 'elektrina' AND node_id_privod IS NULL AND node_id_zpatecka IS NULL "
            "AND topny_okruh IS NULL AND bez_tepla IS NULL) OR "
            "(zpusob_ohrevu = 'topny_okruh' AND node_id_privod IS NOT NULL AND node_id_zpatecka IS NOT NULL "
            "AND node_id_privod <> node_id_zpatecka AND bez_tepla IS NOT NULL)",
            name='vzt_pripojeni_ohrevu',
        ),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".vzt_fid_seq\'::regclass)'))
    vyrobce: Mapped[str | None] = mapped_column('výrobce', String, nullable=True)
    typ: Mapped[str | None] = mapped_column(String, nullable=True)
    vyrobni_cislo: Mapped[str | None] = mapped_column('výrobní_číslo', String, nullable=True)
    rok_vyroby: Mapped[date | None] = mapped_column('rok_výroby', Date, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    topny_okruh: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue())
    node_id_privod: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    node_id_zpatecka: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    bez_tepla: Mapped[bool | None] = mapped_column(Boolean, server_default=FetchedValue(), server_onupdate=FetchedValue())
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTIPOLYGON', srid=3857, spatial_index=False), nullable=True)
    zpusob_ohrevu: Mapped[str] = mapped_column(Text)
    bez_chladu: Mapped[bool | None] = mapped_column(Boolean, server_default=FetchedValue(), server_onupdate=FetchedValue())
    chladivovy_okruh_id: Mapped[str | None] = mapped_column(Text)
    node_id_privod_chladivo: Mapped[int | None] = mapped_column(BigInteger)
    node_id_zpatecka_chladivo: Mapped[int | None] = mapped_column(BigInteger)

    node_id_privod_zvenku: Mapped[int | None] = mapped_column(BigInteger)
    node_id_vyfuk_ven: Mapped[int | None] = mapped_column(BigInteger)
    node_id_vystup_do_prostoru: Mapped[int | None] = mapped_column(BigInteger)
    node_id_zpatecka_z_prostoru: Mapped[int | None] = mapped_column(BigInteger)


class EvidenceVztRozvodyUzly(Base):
    __tablename__ = 'vzt_rozvody_uzly'
    __table_args__ = (
        UniqueConstraint('node_id'),
        _physical_room_fk(),
        ForeignKeyConstraint(['obsluhovana_mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id'], onupdate='CASCADE', name='obsluhovana_mistnost_fk'),
        CheckConstraint("typ IN ('spoj', 'klapka', 'venkovni_zakonceni', 'vyustka')", name='vzt_uzly_typ'),
        CheckConstraint("typ = 'vyustka' OR obsluhovana_mistnost_id IS NULL", name='vzt_uzly_obsluhovana_mistnost'),
        CheckConstraint("typ = 'klapka' OR otevreno IS NULL", name='vzt_uzly_otevreno'),
        Index('vzt_rozvody_uzly_geom_idx', 'geom', postgresql_using='gist'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    node_id: Mapped[int] = mapped_column(BigInteger, server_default=text("nextval('evidence.vzt_rozvody_uzly_node_id_seq'::regclass)"))
    typ: Mapped[str] = mapped_column(Text)
    geom: Mapped[WKBElement] = mapped_column(Geometry('POINT', srid=3857, spatial_index=False))
    budova: Mapped[str | None] = mapped_column(String)
    patro: Mapped[str | None] = mapped_column(String)
    mistnost: Mapped[str | None] = mapped_column('místnost', String)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True))
    obsluhovana_mistnost_id: Mapped[str | None] = mapped_column(Text)
    otevreno: Mapped[bool | None] = mapped_column(Boolean)
    popis: Mapped[str | None] = mapped_column(Text)


class EvidenceVztRozvody(Base):
    __tablename__ = 'VZT ROZVODY'
    __table_args__ = (
        _physical_room_fk(),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, server_default=text("nextval('evidence.vzt_rozvody_fid_seq'::regclass)"))
    geometry: Mapped[WKBElement | None] = mapped_column(Geometry('MULTILINESTRING', srid=3857, spatial_index=False))
    typ: Mapped[str | None] = mapped_column(String)
    budova: Mapped[str | None] = mapped_column(String)
    patro: Mapped[str | None] = mapped_column(String)
    mistnost: Mapped[str | None] = mapped_column('místnost', String)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True))


class EvidenceVztRozvodyTopologie(Base):
    __tablename__ = 'vzt_rozvody'
    delka: Mapped[float | None] = mapped_column(
        Float, Computed("postgis.st_length(postgis.st_transform(geometry, 4326)::postgis.geography)", persisted=True)
    )
    __mapper_args__ = {'eager_defaults': False}
    __table_args__ = (
        _physical_room_fk(),
        ForeignKeyConstraint(['start_node_id'], ['evidence.vzt_rozvody_uzly.node_id'],
                             deferrable=True, initially='DEFERRED'),
        ForeignKeyConstraint(['end_node_id'], ['evidence.vzt_rozvody_uzly.node_id'],
                             deferrable=True, initially='DEFERRED'),
        ForeignKeyConstraint(['vzt_fid'], ['evidence.VZT.fid'], deferrable=True, initially='DEFERRED'),
        CheckConstraint("vetev IN ('vystup_do_prostoru', 'zpatecka_z_prostoru', 'privod_zvenku', 'vyfuk_ven')"),
        CheckConstraint('smer IN (-1, 1)'),
        CheckConstraint('start_node_id <> end_node_id'),
        Index('vzt_rozvody_geometry_idx', 'geometry', postgresql_using='gist'),
        Index('vzt_rozvody_start_node_idx', 'start_node_id'),
        Index('vzt_rozvody_end_node_idx', 'end_node_id'),
        Index('vzt_rozvody_vzt_idx', 'vzt_fid'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    geometry: Mapped[WKBElement] = mapped_column(Geometry('MULTILINESTRING', srid=3857, spatial_index=False))
    typ: Mapped[str | None] = mapped_column(String)
    budova: Mapped[str | None] = mapped_column(String)
    patro: Mapped[str | None] = mapped_column(String)
    mistnost: Mapped[str | None] = mapped_column('místnost', String)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True))
    start_node_id: Mapped[int | None] = mapped_column(BigInteger, server_default=FetchedValue(), server_onupdate=FetchedValue())
    end_node_id: Mapped[int | None] = mapped_column(BigInteger, server_default=FetchedValue(), server_onupdate=FetchedValue())
    vzt_fid: Mapped[int | None] = mapped_column(BigInteger, server_default=FetchedValue(), server_onupdate=FetchedValue())
    vetev: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue())
    smer: Mapped[int | None] = mapped_column(SmallInteger, server_default=FetchedValue(), server_onupdate=FetchedValue())


class EvidenceBojlery(Base):
    __tablename__ = 'BOJLERY'
    __table_args__ = (
        _physical_room_fk(),
        ForeignKeyConstraint(['node_id_privod'], ['evidence.topeni_uzly.node_id']),
        ForeignKeyConstraint(['node_id_zpatecka'], ['evidence.topeni_uzly.node_id']),
        ForeignKeyConstraint(['topny_okruh'], ['evidence.TOPNE_OKRUHY.topny_okruh']),
        ForeignKeyConstraint(['node_id_studena'], ['evidence.vodovodni_uzly.node_id']),
        ForeignKeyConstraint(['node_id_tepla'], ['evidence.vodovodni_uzly.node_id']),
        ForeignKeyConstraint(['node_id_cirkulace'], ['evidence.vodovodni_uzly.node_id']),
        CheckConstraint(
            "node_id_studena <> node_id_tepla AND node_id_studena <> node_id_cirkulace "
            "AND node_id_tepla <> node_id_cirkulace",
            name='bojler_ruzne_vodovodni_uzly',
        ),
        CheckConstraint(
            "(zpusob_ohrevu = 'elektrina' AND node_id_privod IS NULL AND node_id_zpatecka IS NULL "
            "AND topny_okruh IS NULL AND bez_tepla IS NULL) OR "
            "(zpusob_ohrevu = 'topny_okruh' AND node_id_privod IS NOT NULL AND node_id_zpatecka IS NOT NULL "
            "AND node_id_privod <> node_id_zpatecka AND bez_tepla IS NOT NULL)",
            name='bojler_pripojeni_ohrevu',
        ),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    budova: Mapped[str | None] = mapped_column(String)
    patro: Mapped[str | None] = mapped_column(String)
    mistnost: Mapped[str | None] = mapped_column('místnost', String)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True))
    vyrobce: Mapped[str | None] = mapped_column('výrobce', String)
    typ: Mapped[str | None] = mapped_column(String)
    vyrobni_cislo: Mapped[str | None] = mapped_column('výrobní_číslo', String)
    rok_vyroby: Mapped[date | None] = mapped_column('rok_výroby', Date)
    foto: Mapped[str | None] = mapped_column(String)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTIPOLYGON', srid=3857, spatial_index=False))
    zpusob_ohrevu: Mapped[str] = mapped_column(Text)
    node_id_privod: Mapped[int | None] = mapped_column(BigInteger)
    node_id_zpatecka: Mapped[int | None] = mapped_column(BigInteger)
    topny_okruh: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue())
    bez_tepla: Mapped[bool | None] = mapped_column(Boolean, server_default=FetchedValue(), server_onupdate=FetchedValue())
    node_id_studena: Mapped[int | None] = mapped_column(BigInteger)
    node_id_tepla: Mapped[int | None] = mapped_column(BigInteger)
    node_id_cirkulace: Mapped[int | None] = mapped_column(BigInteger)


class EvidenceZdvihaciPlosiny(Base):
    __tablename__ = 'ZDVIHACÍ PLOŠINY'
    __table_args__ = {'schema': 'evidence'}
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".zdvihaci_plosiny_fid_seq\'::regclass)'))
    vyrobni_cislo: Mapped[str | None] = mapped_column('výrobní_číslo', String, nullable=True)
    typ: Mapped[str | None] = mapped_column(String(100), nullable=True)
    nosnost: Mapped[int | None] = mapped_column(Integer, nullable=True)
    vyrobce: Mapped[str | None] = mapped_column('výrobce', String(100), nullable=True)
    rok_vyroby: Mapped[str | None] = mapped_column('rok_výroby', String(10), nullable=True)
    vyska_zdvihu: Mapped[float | None] = mapped_column('výška_zdvihu', REAL, nullable=True)
    budova: Mapped[str | None] = mapped_column(String(20), nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidencePlynovaZarizeni(Base):
    __tablename__ = 'PLYNOVÁ ZAŘÍZENÍ'
    __table_args__ = (
        _physical_room_fk(),
        ForeignKeyConstraint(['node_id'], ['evidence.plynovodni_uzly.node_id'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['spalinova_cesta_id'], ['evidence.SPALINOVÉ CESTY.spalinova_cesta_id'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['zdroj_tepla_id'], ['evidence.ZDROJE_TEPLA.zdroj_tepla_id'], ondelete='SET NULL', onupdate='CASCADE'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".plynova_zarizeni_fid_seq\'::regclass)'))
    vyrobce: Mapped[str | None] = mapped_column('výrobce', String(15), nullable=True)
    druh: Mapped[str | None] = mapped_column(String(15), nullable=True)
    typ: Mapped[str | None] = mapped_column(String(30), nullable=True)
    vyrobni_cislo: Mapped[str | None] = mapped_column('výrobní_číslo', String, nullable=True)
    vykon: Mapped[Decimal | None] = mapped_column('výkon', Numeric, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String(10), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(10), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(10), nullable=True)
    spalinova_cesta_id: Mapped[str | None] = mapped_column(String(10), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    bez_plynu: Mapped[bool | None] = mapped_column(Boolean, nullable=True, server_default=text('true'))
    zdroj_tepla_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceMistnosti(Base):
    __tablename__ = 'MÍSTNOSTI'
    __table_args__ = (
        ForeignKeyConstraint(['budova'], ['evidence.BUDOVY.budova']),
        UniqueConstraint('mistnost_id'),
        UniqueConstraint('budova', 'místnost', name='mistnosti_budova_oznaceni'),
        CheckConstraint("strpos(budova,'_')=0 AND strpos(\"místnost\",'_')=0", name='mistnosti_oznaceni_bez_oddelovace'),
        UniqueConstraint('budova', 'místnost', 'mistnost_id', name='mistnosti_umisteni_klic'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".mistnosti_fid_seq\'::regclass)'))
    mistnost: Mapped[str | None] = mapped_column('místnost', String(80), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(80), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(10), nullable=True)
    najemce: Mapped[str | None] = mapped_column('nájemce', String(35), nullable=True)
    popis: Mapped[str | None] = mapped_column(String, nullable=True)
    plocha: Mapped[float | None] = mapped_column(REAL, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTIPOLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceMistnostiZamekParovani(Base):
    __tablename__ = 'mistnosti_zamek_parovani'
    __table_args__ = (CheckConstraint('id'), {'schema': 'evidence'})
    id: Mapped[bool] = mapped_column(Boolean, primary_key=True)


class EvidenceOptickeVany(Base):
    __tablename__ = 'OPTICKÉ VANY'
    __table_args__ = (
        ForeignKeyConstraint(['rack'], ['evidence.RACKY.označení']),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".opticke_vany_fid_seq\'::regclass)'))
    oznaceni: Mapped[str | None] = mapped_column('označení', String, nullable=True)
    rack: Mapped[str | None] = mapped_column(String, nullable=True)
    mod: Mapped[str | None] = mapped_column(String, nullable=True)
    pocet_portu: Mapped[int | None] = mapped_column('počet_portů', BigInteger, nullable=True)
    obsazenych: Mapped[int | None] = mapped_column('obsazených', BigInteger, nullable=True)
    smer: Mapped[str | None] = mapped_column('směr', String(10), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)


class EvidenceKamery(Base):
    __tablename__ = 'KAMERY'
    __table_args__ = {'schema': 'evidence'}
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".kamery_fid_seq\'::regclass)'))
    oznaceni: Mapped[str | None] = mapped_column('označení', String, nullable=True)
    pripojeno_v_racku: Mapped[str | None] = mapped_column('připojeno_v_racku', String, nullable=True)
    zoom: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    nvr: Mapped[int | None] = mapped_column('NVR', BigInteger, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    dosah_m: Mapped[int | None] = mapped_column('dosah (m)', Integer, nullable=True)
    fov: Mapped[int | None] = mapped_column('FOV', Integer, nullable=True)
    infra_senzor: Mapped[bool | None] = mapped_column('infra senzor', Boolean, nullable=True)
    uhel: Mapped[int | None] = mapped_column('úhel', Integer, nullable=True)
    dosah_infra_m: Mapped[int | None] = mapped_column('dosah infra (m)', BigInteger, nullable=True)
    foto: Mapped[str | None] = mapped_column(Text, nullable=True)
    dokumenty: Mapped[str | None] = mapped_column(Text, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)


class EvidenceRacky(Base):
    __tablename__ = 'RACKY'
    __table_args__ = (
        UniqueConstraint('označení'),
        _pending_room_fk(),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".racky_fid_seq\'::regclass)'))
    oznaceni: Mapped[str | None] = mapped_column('označení', String, nullable=True)
    typ: Mapped[str | None] = mapped_column(String, nullable=True)
    pocet_u: Mapped[int | None] = mapped_column('počet_U', BigInteger, nullable=True)
    obsazenych: Mapped[int | None] = mapped_column('obsazených', BigInteger, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    foto: Mapped[str | None] = mapped_column(Text, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue())
    dokumenty: Mapped[str | None] = mapped_column(Text, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceMarSkrine(Base):
    __tablename__ = 'MAR SKŘÍNĚ'
    __table_args__ = (
        _physical_room_fk(),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".mar_skrine_fid_seq\'::regclass)'))
    mistnost: Mapped[str | None] = mapped_column('místnost', String(15), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(15), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(15), nullable=True)
    oznaceni: Mapped[str | None] = mapped_column('označení', String(15), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidencePatra(Base):
    __tablename__ = 'PATRA'
    __table_args__ = (
        ForeignKeyConstraint(['budova'], ['evidence.BUDOVY.budova'], ondelete='RESTRICT', onupdate='CASCADE'),
        UniqueConstraint('budova', 'patro'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".patra_fid_seq\'::regclass)'))
    budova: Mapped[str] = mapped_column(String(10), nullable=False)
    patro: Mapped[str] = mapped_column(Text, nullable=False)
    poradi: Mapped[int] = mapped_column(Integer, nullable=False)
    popis: Mapped[str | None] = mapped_column(Text, nullable=True)


class EvidenceDvere(Base):
    __tablename__ = 'DVEŘE'
    __table_args__ = (
        _physical_room_fk(),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".dvere_fid_seq\'::regclass)'))
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    pozarni_odolnost: Mapped[str | None] = mapped_column('požární odolnost', String(50), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    sirka: Mapped[int | None] = mapped_column('šířka', BigInteger, nullable=True)
    vyska: Mapped[int | None] = mapped_column('výška', BigInteger, nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTILINESTRING', srid=3857, spatial_index=False), nullable=True)


class EvidenceVytahy(Base):
    __tablename__ = 'VÝTAHY'
    __table_args__ = (
        ForeignKeyConstraint(['budova'], ['evidence.BUDOVY.budova']),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".vytahy_fid_seq\'::regclass)'))
    vyrobni_cislo: Mapped[str | None] = mapped_column('výrobní_číslo', String, nullable=True)
    uvedeni_do_provozu: Mapped[date | None] = mapped_column('uvedení_do_provozu', Date, nullable=True)
    pocet_stanic: Mapped[int | None] = mapped_column('počet_stanic', BigInteger, nullable=True)
    budova: Mapped[str | None] = mapped_column(String(10), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTIPOLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceHranicePbr(Base):
    __tablename__ = 'HRANICE PBŘ'
    __table_args__ = (
        ForeignKeyConstraint(['budova'], ['evidence.BUDOVY.budova']),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".hranice_pbr_fid_seq\'::regclass)'))
    budova: Mapped[str | None] = mapped_column(String(10), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(10), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTILINESTRING', srid=3857, spatial_index=False), nullable=True)


class EvidenceSwitche(Base):
    __tablename__ = 'SWITCHE'
    __table_args__ = (
        ForeignKeyConstraint(['rack'], ['evidence.RACKY.označení']),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".switche_fid_seq\'::regclass)'))
    oznaceni: Mapped[str | None] = mapped_column('označení', String, nullable=True)
    rack: Mapped[str | None] = mapped_column(String, nullable=True)
    poe: Mapped[bool | None] = mapped_column('POE', Boolean, nullable=True)
    pocet_portu: Mapped[int | None] = mapped_column('počet_portů', BigInteger, nullable=True)
    obsazenych: Mapped[int | None] = mapped_column('obsazených', BigInteger, nullable=True)
    vlan: Mapped[int | None] = mapped_column('VLAN', BigInteger, nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)


class EvidenceKlimatizace(Base):
    __tablename__ = 'KLIMATIZACE'
    __mapper_args__ = {'eager_defaults': False}
    __table_args__ = (
        ForeignKeyConstraint(['chladivovy_okruh_id'], ['evidence.CHLADIVOVE_OKRUHY.chladivovy_okruh_id'], onupdate='CASCADE'),
        ForeignKeyConstraint(['chladivovy_okruh_id','node_id_privod_chladivo'],
                             ['evidence.chladivove_uzly.chladivovy_okruh_id','evidence.chladivove_uzly.node_id']),
        ForeignKeyConstraint(['chladivovy_okruh_id','node_id_zpatecka_chladivo'],
                             ['evidence.chladivove_uzly.chladivovy_okruh_id','evidence.chladivove_uzly.node_id']),
        CheckConstraint('chladivovy_okruh_id IS NOT NULL OR (node_id_privod_chladivo IS NULL AND '
                        'node_id_zpatecka_chladivo IS NULL AND bez_chladu IS NULL)', name='klimatizace_chlazeni_okruh'),
        CheckConstraint('node_id_privod_chladivo <> node_id_zpatecka_chladivo', name='klimatizace_chlazeni_ruzne_uzly'),
        Index('klimatizace_chladivo_privod_idx', 'chladivovy_okruh_id', 'node_id_privod_chladivo'),
        Index('klimatizace_chladivo_zpatecka_idx', 'chladivovy_okruh_id', 'node_id_zpatecka_chladivo'),
        CheckConstraint("druh IN ('venkovní', 'vnitřní')", name='klimatizace_druh'),
        CheckConstraint("mimo_provoz IS NULL OR druh IS NOT DISTINCT FROM 'venkovní'", name='klimatizace_odstaveni'),
        _physical_room_fk(),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".klimatizace_fid_seq\'::regclass)'))
    vyrobce: Mapped[str | None] = mapped_column('výrobce', String, nullable=True)
    typ: Mapped[str | None] = mapped_column(String, nullable=True)
    chladivo: Mapped[str | None] = mapped_column(String, nullable=True)
    rok_vyroby: Mapped[date | None] = mapped_column('rok_výroby', Date, nullable=True)
    evidencni_kniha: Mapped[int | None] = mapped_column('evidenční_kniha', BigInteger, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    vyrobni_cislo: Mapped[str | None] = mapped_column('výrobní_číslo', String, nullable=True)
    mnozstvi_chladiva_kg: Mapped[Decimal | None] = mapped_column('množství_chladiva_(kg)', Numeric, nullable=True)
    druh: Mapped[str | None] = mapped_column(String(50), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)
    mimo_provoz: Mapped[bool | None] = mapped_column(Boolean)
    bez_chladu: Mapped[bool | None] = mapped_column(Boolean, server_default=FetchedValue(), server_onupdate=FetchedValue())
    chladivovy_okruh_id: Mapped[str | None] = mapped_column(Text)
    node_id_privod_chladivo: Mapped[int | None] = mapped_column(BigInteger)
    node_id_zpatecka_chladivo: Mapped[int | None] = mapped_column(BigInteger)


class EvidenceSpalinoveCesty(Base):
    __tablename__ = 'SPALINOVÉ CESTY'
    __table_args__ = (
        _physical_room_fk(),
        UniqueConstraint('spalinova_cesta_id'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".spalinove_cesty_fid_seq\'::regclass)'))
    mistnost: Mapped[str | None] = mapped_column('místnost', String(15), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(15), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(5), nullable=True)
    spalinova_cesta_id: Mapped[str | None] = mapped_column(String(10), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='CURVEPOLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceZavory(Base):
    __tablename__ = 'ZÁVORY'
    __table_args__ = (
        ForeignKeyConstraint(['budova'], ['evidence.BUDOVY.budova']),
        ForeignKeyConstraint(['budova'], ['evidence.BUDOVY.budova']),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".zavory_fid_seq\'::regclass)'))
    cislo: Mapped[int | None] = mapped_column('číslo', Integer, nullable=True)
    popis: Mapped[str | None] = mapped_column(String, nullable=True)
    budova: Mapped[str | None] = mapped_column(Text, nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    tel_cislo: Mapped[int | None] = mapped_column('tel_číslo', BigInteger, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTILINESTRING', srid=3857, spatial_index=False), nullable=True)


class EvidenceTopeniPotrubi(Base):
    __tablename__ = 'topeni_potrubi'
    delka: Mapped[float | None] = mapped_column(
        Float, Computed(PIPE_LENGTH_EXPRESSION, persisted=True)
    )
    __table_args__ = (
        _pending_room_fk(),
        CheckConstraint("cast_systemu IN ('topny_okruh', 'zdrojovy_okruh')", name='topeni_potrubi_cast_systemu_chk'),
        CheckConstraint('smer IN (-1, 1)', name='topeni_potrubi_smer_chk'),
        CheckConstraint('start_node_id <> end_node_id', name='topeni_potrubi_start_end_diff_chk'),
        CheckConstraint("vetev_systemu IN ('privod', 'zpatecka')", name='topeni_potrubi_vetev_systemu_chk'),
        ForeignKeyConstraint(['end_node_id'], ['evidence.topeni_uzly.node_id'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['start_node_id'], ['evidence.topeni_uzly.node_id'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['zdroj_tepla_id'], ['evidence.ZDROJE_TEPLA.zdroj_tepla_id'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['topny_okruh'], ['evidence.TOPNE_OKRUHY.topny_okruh'], ondelete='SET NULL', onupdate='CASCADE'),
        UniqueConstraint('edge_id'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".topeni_potrubi_fid_seq\'::regclass)'))
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue(), nullable=True)
    popis: Mapped[str | None] = mapped_column(String(100), nullable=True)
    topny_okruh: Mapped[str | None] = mapped_column(String(100), nullable=True)
    edge_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, server_default=text('nextval(\'"evidence".topeni_potrubi_edge_id_seq\'::regclass)'))
    start_node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    end_node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    otevreno: Mapped[bool | None] = mapped_column('otevřeno', Boolean, nullable=True, server_default=text('true'))
    dn: Mapped[int | None] = mapped_column('DN', Integer, nullable=True)
    material: Mapped[str | None] = mapped_column('materiál', Text, nullable=True)
    bez_tepla: Mapped[bool | None] = mapped_column(Boolean, nullable=True, server_default=text('true'))
    mereno_kalorimetrem: Mapped[str | None] = mapped_column(Text, nullable=True)
    smer: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    cast_systemu: Mapped[str] = mapped_column(Text, nullable=False)
    zdroj_tepla_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    vetev_systemu: Mapped[str | None] = mapped_column(Text, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTILINESTRING', srid=3857, spatial_index=False), nullable=True)


class EvidenceTlakoveNadoby(Base):
    __tablename__ = 'TLAKOVÉ NÁDOBY'
    __table_args__ = (
        _physical_room_fk(),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".tlakove_nadoby_fid_seq\'::regclass)'))
    objem: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    foto: Mapped[str | None] = mapped_column(Text, nullable=True)
    vyrobni_cislo: Mapped[str | None] = mapped_column('výrobní_číslo', String, nullable=True)
    vyrobce: Mapped[str | None] = mapped_column('výrobce', String(50), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(20), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(10), nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String(20), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)
    oznaceni: Mapped[str | None] = mapped_column('označení', String(20), nullable=True)


class EvidenceTopneOkruhy(Base):
    __tablename__ = 'TOPNE_OKRUHY'
    __table_args__ = (
        CheckConstraint('start_node_id <> end_node_id', name='topne_okruhy_start_end_diff_chk'),
        ForeignKeyConstraint(['budova'], ['evidence.BUDOVY.budova'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['end_node_id'], ['evidence.topeni_uzly.node_id'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['start_node_id'], ['evidence.topeni_uzly.node_id'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['zdroj_tepla_id'], ['evidence.ZDROJE_TEPLA.zdroj_tepla_id'], ondelete='SET NULL', onupdate='CASCADE'),
        UniqueConstraint('mereno_kalorimetrem'),
        {'schema': 'evidence'},
    )
    topny_okruh: Mapped[str] = mapped_column(Text, primary_key=True, nullable=False)
    nazev: Mapped[str] = mapped_column(Text, nullable=False)
    popis: Mapped[str | None] = mapped_column(Text, nullable=True)
    budova: Mapped[str | None] = mapped_column(String(10), nullable=True)
    mereno_kalorimetrem: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    bez_tepla: Mapped[bool | None] = mapped_column(Boolean, nullable=True, server_default=text('true'))
    zdroj_tepla_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    end_node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)


class EvidenceRozvodoveSkrine(Base):
    __tablename__ = 'ROZVODOVÉ SKŘÍNĚ'
    __table_args__ = (
        _physical_room_fk(),
        UniqueConstraint('node_id', name='rozvodove_skrine_node_id_key'),
        ForeignKeyConstraint(
            ['node_id', 'elektrina_uzel_typ'], ['evidence.elektrina_uzly.node_id', 'evidence.elektrina_uzly.typ'],
            name='rozvodove_skrine_elektrina_uzel_fk',
        ),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".rozvodove_skrine_fid_seq\'::regclass)'))
    mistnost: Mapped[str | None] = mapped_column('místnost', String(15), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(15), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(15), nullable=True)
    oznaceni: Mapped[str | None] = mapped_column('označení', String(15), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger)
    elektrina_uzel_typ: Mapped[str | None] = mapped_column(
        Text, Computed("'rozvodova_skrin'::text", persisted=True)
    )
    privody: Mapped[list[EvidenceElektrinaVedeni]] = relationship(
        primaryjoin=(
            'and_(EvidenceRozvodoveSkrine.node_id == EvidenceElektrinaVedeni.end_skrin_node_id, '
            'EvidenceElektrinaVedeni.vyrazeno_dne.is_(None))'
        ),
        foreign_keys='EvidenceElektrinaVedeni.end_skrin_node_id',
        order_by='EvidenceElektrinaVedeni.fid',
        viewonly=True,
    )


class EvidenceElektrinaUzly(Base):
    __tablename__ = 'elektrina_uzly'
    __table_args__ = (
        UniqueConstraint('node_id', name='elektrina_uzly_node_id_key'),
        UniqueConstraint('node_id', 'typ', name='elektrina_uzly_node_typ_key'),
        CheckConstraint(
            "typ IN ('zdroj', 'rozvodova_skrin', 'koncove_zarizeni', 'elektromer', 'jisteni')",
            name='elektrina_uzly_typ_check',
        ),
        CheckConstraint(
            "jmenovity_proud_a IS NULL OR"
            " (typ = 'jisteni' AND jmenovity_proud_a > 0 AND jmenovity_proud_a < 'Infinity'::numeric)",
            name='elektrina_uzly_proud_check',
        ),
        CheckConstraint(
            "(typ <> 'elektromer' AND skrin_node_id IS NULL AND vedeni_fid IS NULL AND strana_vedeni IS NULL)"
            " OR (typ = 'elektromer' AND skrin_node_id IS NOT NULL AND vedeni_fid IS NOT NULL"
            " AND strana_vedeni IS NOT NULL AND strana_vedeni IN ('zacatek', 'konec'))",
            name='elektrina_uzly_mereni_check',
        ),
        ForeignKeyConstraint(
            ['vedeni_fid', 'mereny_start_node_id'],
            ['evidence.elektrina_vedeni.fid', 'evidence.elektrina_vedeni.start_skrin_node_id'],
            name='elektrina_uzly_mereny_start_fk', use_alter=True,
        ),
        ForeignKeyConstraint(
            ['vedeni_fid', 'mereny_end_node_id'],
            ['evidence.elektrina_vedeni.fid', 'evidence.elektrina_vedeni.end_skrin_node_id'],
            name='elektrina_uzly_mereny_end_fk', use_alter=True,
        ),
        Index('elektrina_uzly_geom_idx', 'geom', postgresql_using='gist'),
        Index('elektrina_uzly_skrin_idx', 'skrin_node_id'),
        Index('elektrina_uzly_vedeni_idx', 'vedeni_fid'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    node_id: Mapped[int] = mapped_column(BigInteger, Identity())
    typ: Mapped[str] = mapped_column(Text)
    popis: Mapped[str | None] = mapped_column(Text)
    jmenovity_proud_a: Mapped[Decimal | None] = mapped_column(Numeric(8, 3))
    geom: Mapped[WKBElement] = mapped_column(Geometry('POINT', srid=3857, spatial_index=False))
    skrin_node_id: Mapped[int | None] = mapped_column(BigInteger)
    vedeni_fid: Mapped[int | None] = mapped_column(BigInteger)
    strana_vedeni: Mapped[str | None] = mapped_column(
        Text, comment='Strana měřeného kabelu v osazovací skříni podle zapojení.'
    )
    mereny_start_node_id: Mapped[int | None] = mapped_column(
        BigInteger, Computed("CASE WHEN strana_vedeni = 'zacatek' THEN skrin_node_id END", persisted=True)
    )
    mereny_end_node_id: Mapped[int | None] = mapped_column(
        BigInteger, Computed("CASE WHEN strana_vedeni = 'konec' THEN skrin_node_id END", persisted=True)
    )


class EvidenceElektrinaVedeni(Base):
    __tablename__ = 'elektrina_vedeni'
    # Jištění se může změnit až po dokončení příkazu nebo změnou jiného kabelu.
    __mapper_args__ = {'eager_defaults': False}
    __table_args__ = (
        ForeignKeyConstraint(
            ['start_node_id', 'start_typ'], ['evidence.elektrina_uzly.node_id', 'evidence.elektrina_uzly.typ'],
            name='elektrina_vedeni_start_fk',
        ),
        ForeignKeyConstraint(
            ['end_node_id', 'end_typ'], ['evidence.elektrina_uzly.node_id', 'evidence.elektrina_uzly.typ'],
            name='elektrina_vedeni_end_fk',
        ),
        ForeignKeyConstraint(
            ['start_skrin_node_id'], ['evidence.ROZVODOVÉ SKŘÍNĚ.node_id'], name='elektrina_vedeni_start_skrin_fk'
        ),
        ForeignKeyConstraint(
            ['end_skrin_node_id'], ['evidence.ROZVODOVÉ SKŘÍNĚ.node_id'], name='elektrina_vedeni_end_skrin_fk'
        ),
        ForeignKeyConstraint(['jisteni'], ['evidence.elektrina_uzly.node_id'], name='elektrina_vedeni_jisteni_fk'),
        CheckConstraint('start_node_id <> end_node_id', name='elektrina_vedeni_ruzne_uzly_check'),
        CheckConstraint(
            "(start_typ = 'zdroj' AND end_typ IN ('rozvodova_skrin', 'jisteni'))"
            " OR (start_typ IN ('rozvodova_skrin', 'jisteni')"
            " AND end_typ IN ('rozvodova_skrin', 'koncove_zarizeni', 'jisteni'))",
            name='elektrina_vedeni_typy_check',
        ),
        UniqueConstraint('fid', 'start_skrin_node_id', name='elektrina_vedeni_fid_start_skrin_key'),
        UniqueConstraint('fid', 'end_skrin_node_id', name='elektrina_vedeni_fid_end_skrin_key'),
        Index('elektrina_vedeni_geom_idx', 'geom', postgresql_using='gist'),
        Index('elektrina_vedeni_start_idx', 'start_node_id'),
        Index('elektrina_vedeni_end_idx', 'end_node_id'),
        Index('elektrina_vedeni_start_skrin_idx', 'start_skrin_node_id'),
        Index('elektrina_vedeni_end_skrin_idx', 'end_skrin_node_id'),
        Index('elektrina_vedeni_jisteni_idx', 'jisteni'),
        Index(
            'elektrina_vedeni_jediny_privod_idx', 'end_node_id', unique=True,
            postgresql_where=text("vyrazeno_dne IS NULL AND end_typ IN ('koncove_zarizeni', 'jisteni')"),
        ),
        Index(
            'elektrina_vedeni_jisteni_vyvod_idx', 'start_node_id', unique=True,
            postgresql_where=text("vyrazeno_dne IS NULL AND start_typ = 'jisteni'"),
        ),
        Index('elektrina_vedeni_uzemi_idx', 'uzemi_fid'),
        Index('elektrina_vedeni_pridani_idx', 'pridani_zmena_fid'),
        Index('elektrina_vedeni_odebrani_idx', 'odebrani_zmena_fid'),
        CheckConstraint("napeti_kv > 0 AND napeti_kv <> 'NaN'::numeric", name='elektrina_vedeni_napeti_check'),
        CheckConstraint("druh_vedeni IN ('venkovni', 'kabelove')", name='elektrina_vedeni_druh_check'),
        CheckConstraint(
            "(rok_uvedeni IS NULL OR (uvedeno_dne IS NULL AND rok_uvedeni BETWEEN 1800 AND 9999))"
            " AND (NOT stari_odhad OR ((rok_uvedeni IS NOT NULL OR uvedeno_dne IS NOT NULL)"
            " AND nullif(btrim(stari_podklad), '') IS NOT NULL))",
            name='elektrina_vedeni_stari_check',
        ),
        CheckConstraint(
            "(uvedeno_dne IS NULL OR vyrazeno_dne >= uvedeno_dne)"
            " AND (rok_uvedeni IS NULL OR extract(year FROM vyrazeno_dne) >= rok_uvedeni)",
            name='elektrina_vedeni_data_check',
        ),
        CheckConstraint(ELEKTRINA_DOKLAD_DELKY_CHECK, name='elektrina_vedeni_delka_podklad_check'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    start_node_id: Mapped[int] = mapped_column(BigInteger)
    end_node_id: Mapped[int] = mapped_column(BigInteger)
    start_typ: Mapped[str] = mapped_column(Text)
    end_typ: Mapped[str] = mapped_column(Text)
    start_skrin_node_id: Mapped[int | None] = mapped_column(
        BigInteger, Computed("CASE WHEN start_typ = 'rozvodova_skrin' THEN start_node_id END", persisted=True)
    )
    end_skrin_node_id: Mapped[int | None] = mapped_column(
        BigInteger, Computed("CASE WHEN end_typ = 'rozvodova_skrin' THEN end_node_id END", persisted=True)
    )
    oznaceni: Mapped[str | None] = mapped_column(Text)
    typ_kabelu: Mapped[str | None] = mapped_column(Text)
    popis: Mapped[str | None] = mapped_column(Text)
    geom: Mapped[WKBElement] = mapped_column(Geometry('LINESTRING', srid=3857, spatial_index=False))
    delka: Mapped[float | None] = mapped_column(
        DOUBLE_PRECISION, Computed(PIPE_LENGTH_EXPRESSION, persisted=True),
        comment='Délka úseku v metrech (2D, elipsoid WGS 84).',
    )
    jisteni: Mapped[int | None] = mapped_column(
        BigInteger, server_default=FetchedValue(), server_onupdate=FetchedValue(),
        comment='Node_id shodného nejbližšího jištění na všech živých trasách. U vyřazeného kabelu se již nepřepočítává.',
    )

    uzemi_fid: Mapped[int | None] = mapped_column(BigInteger, ForeignKey('evidence.elektrina_uzemi.fid'))
    napeti_kv: Mapped[Decimal | None] = mapped_column(Numeric(9, 3))
    druh_vedeni: Mapped[str | None] = mapped_column(Text)
    uvedeno_dne: Mapped[date | None] = mapped_column(Date)
    rok_uvedeni: Mapped[int | None] = mapped_column(SmallInteger)
    stari_odhad: Mapped[bool] = mapped_column(Boolean, server_default=text('false'))
    stari_podklad: Mapped[str | None] = mapped_column(Text)
    vyrazeno_dne: Mapped[date | None] = mapped_column(Date)
    dolozena_delka_m: Mapped[Decimal | None] = mapped_column(Numeric(12, 3))
    delka_podklad: Mapped[str | None] = mapped_column(Text)
    pridani_zmena_fid: Mapped[int | None] = mapped_column(BigInteger, ForeignKey('evidence.elektrina_zmeny.fid'))
    odebrani_zmena_fid: Mapped[int | None] = mapped_column(BigInteger, ForeignKey('evidence.elektrina_zmeny.fid'))


class EvidenceElektrinaUzemi(Base):
    __tablename__ = 'elektrina_uzemi'
    __table_args__ = (
        UniqueConstraint('id_uzemi', name='elektrina_uzemi_id_key'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    nazev: Mapped[str] = mapped_column(Text)
    drzitel_licence: Mapped[str] = mapped_column(Text)
    evidencni_cislo: Mapped[str] = mapped_column(Text)
    id_uzemi: Mapped[str] = mapped_column(Text)


class EvidenceElektrinaZmeny(Base):
    __tablename__ = 'elektrina_zmeny'
    __table_args__ = (
        Index('elektrina_zmeny_uzemi_datum_idx', 'uzemi_fid', 'datum'),
        CheckConstraint("zmena_kapacity_mwe <> 'NaN'::numeric", name='elektrina_zmeny_kapacita_check'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    uzemi_fid: Mapped[int] = mapped_column(BigInteger, ForeignKey('evidence.elektrina_uzemi.fid'))
    datum: Mapped[date] = mapped_column(Date)
    popis: Mapped[str] = mapped_column(Text)
    zmena_kapacity_mwe: Mapped[Decimal | None] = mapped_column(Numeric(14, 5))
    podklad: Mapped[str | None] = mapped_column(Text)


class EvidenceElektrinaTrafostanice(Base):
    __tablename__ = 'elektrina_trafostanice'
    __table_args__ = (
        UniqueConstraint('uzemi_fid', 'oznaceni', name='elektrina_ts_oznaceni_key'),
        CheckConstraint(
            "vstupni_napeti_kv > 0 AND vstupni_napeti_kv <> 'NaN'::numeric"
            " AND vystupni_napeti_kv > 0 AND vystupni_napeti_kv <> 'NaN'::numeric",
            name='elektrina_ts_napeti_check',
        ),
        CheckConstraint('vyrazeno_dne >= uvedeno_dne', name='elektrina_ts_data_check'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    uzemi_fid: Mapped[int] = mapped_column(BigInteger, ForeignKey('evidence.elektrina_uzemi.fid'))
    oznaceni: Mapped[str] = mapped_column(Text)
    vstupni_napeti_kv: Mapped[Decimal | None] = mapped_column(Numeric(9, 3))
    vystupni_napeti_kv: Mapped[Decimal | None] = mapped_column(Numeric(9, 3))
    uvedeno_dne: Mapped[date | None] = mapped_column(Date)
    vyrazeno_dne: Mapped[date | None] = mapped_column(Date)


class EvidenceElektrinaFyzickeTrasy(Base):
    __tablename__ = 'elektrina_trasy'
    __table_args__ = (
        CheckConstraint(ELEKTRINA_DOKLAD_DELKY_CHECK, name='elektrina_trasy_delka_podklad_check'),
        Index('elektrina_trasy_geom_idx', 'geom', postgresql_using='gist'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    oznaceni: Mapped[str] = mapped_column(Text)
    geom: Mapped[WKBElement] = mapped_column(Geometry('LINESTRING', srid=3857, spatial_index=False))
    delka: Mapped[float | None] = mapped_column(DOUBLE_PRECISION, Computed(PIPE_LENGTH_EXPRESSION, persisted=True))
    dolozena_delka_m: Mapped[Decimal | None] = mapped_column(Numeric(12, 3))
    delka_podklad: Mapped[str | None] = mapped_column(Text)


class EvidenceElektrinaVedeniTrasy(Base):
    __tablename__ = 'elektrina_vedeni_trasy'
    __table_args__ = (
        PrimaryKeyConstraint('vedeni_fid', 'trasa_fid', name='elektrina_vedeni_trasy_pkey'),
        UniqueConstraint('vedeni_fid', 'poradi', name='elektrina_vedeni_trasy_poradi_key'),
        CheckConstraint('poradi > 0', name='elektrina_vedeni_trasy_poradi_check'),
        Index('elektrina_vedeni_trasy_trasa_idx', 'trasa_fid'),
        {'schema': 'evidence'},
    )
    vedeni_fid: Mapped[int] = mapped_column(BigInteger, ForeignKey('evidence.elektrina_vedeni.fid'))
    trasa_fid: Mapped[int] = mapped_column(BigInteger, ForeignKey('evidence.elektrina_trasy.fid'))
    poradi: Mapped[int] = mapped_column(Integer)


class EvidenceElektrinaVedeniTs(Base):
    __tablename__ = 'elektrina_vedeni_ts'
    __table_args__ = (
        CheckConstraint('platnost_do > platnost_od', name='elektrina_vedeni_ts_data_check'),
        ExcludeConstraint(
            (literal_column("numrange(vedeni_fid::numeric, vedeni_fid::numeric, '[]')"), '&&'),
            (literal_column("daterange(platnost_od, platnost_do, '[)')"), '&&'),
            using='gist', name='elektrina_vedeni_ts_bez_prekryvu',
        ),
        Index('elektrina_vedeni_ts_vedeni_idx', 'vedeni_fid'),
        Index('elektrina_vedeni_ts_ts_idx', 'ts_fid'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    vedeni_fid: Mapped[int] = mapped_column(BigInteger, ForeignKey('evidence.elektrina_vedeni.fid'))
    ts_fid: Mapped[int] = mapped_column(BigInteger, ForeignKey('evidence.elektrina_trafostanice.fid'))
    platnost_od: Mapped[date] = mapped_column(Date)
    platnost_do: Mapped[date | None] = mapped_column(Date)


class EvidenceElektrinaVykazOm(Base):
    __tablename__ = 'elektrina_vykaz_om'
    __table_args__ = (
        PrimaryKeyConstraint('uzemi_fid', 'rok', 'napeti_kv', name='elektrina_vykaz_om_pkey'),
        CheckConstraint(
            "rok BETWEEN 1800 AND 9999 AND napeti_kv > 0 AND napeti_kv <> 'NaN'::numeric AND pocet_om >= 0",
            name='elektrina_vykaz_om_hodnoty_check',
        ),
        {'schema': 'evidence'},
    )
    uzemi_fid: Mapped[int] = mapped_column(BigInteger, ForeignKey('evidence.elektrina_uzemi.fid'))
    rok: Mapped[int] = mapped_column(SmallInteger)
    napeti_kv: Mapped[Decimal] = mapped_column(Numeric(9, 3))
    pocet_om: Mapped[int] = mapped_column(Integer)
    podklad: Mapped[str] = mapped_column(Text)


class EvidenceElektrinaVykazy(Base):
    __tablename__ = 'elektrina_vykazy'
    __table_args__ = (
        UniqueConstraint('uzemi_fid', 'typ', 'rok', 'verze', name='elektrina_vykazy_verze_key'),
        CheckConstraint(
            "typ IN ('ERU-E4', '12-L', 'kvalita_udrzba') AND rok BETWEEN 1800 AND 9999 AND verze > 0",
            name='elektrina_vykazy_identita_check',
        ),
        CheckConstraint("jsonb_typeof(obsah) = 'object'", name='elektrina_vykazy_obsah_check'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    uzemi_fid: Mapped[int] = mapped_column(BigInteger, ForeignKey('evidence.elektrina_uzemi.fid'))
    typ: Mapped[str] = mapped_column(Text)
    rok: Mapped[int] = mapped_column(SmallInteger)
    verze: Mapped[int] = mapped_column(Integer)
    metodika: Mapped[str] = mapped_column(Text)
    obsah: Mapped[dict] = mapped_column(JSONB)
    podklad: Mapped[str | None] = mapped_column(Text)


class EvidenceElektrinaTrasy(Base):
    """Čtecí mapování databázového pohledu s trasami ke zdroji."""

    __tablename__ = 'v_elektrina_trasy'
    __table_args__ = {'schema': 'evidence'}

    objekt: Mapped[str] = mapped_column(Text, primary_key=True)
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger)
    zdroj_node_id: Mapped[int | None] = mapped_column(BigInteger)
    stav_trasy: Mapped[str] = mapped_column(Text)
    trasa_uzly: Mapped[list[int]] = mapped_column(ARRAY(BigInteger))
    trasa_vedeni: Mapped[tuple[int, ...]] = mapped_column(ARRAY(BigInteger, as_tuple=True), primary_key=True)
    jisteni: Mapped[int | None] = mapped_column(BigInteger)


class EvidenceSekcniVrata(Base):
    __tablename__ = 'SEKČNÍ VRATA'
    __table_args__ = (
        _physical_room_fk(),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".sekcni_vrata_fid_seq\'::regclass)'))
    vyrobni_cislo: Mapped[str | None] = mapped_column('výrobní_číslo', String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    servisni_cislo: Mapped[int | None] = mapped_column('servisní_číslo', BigInteger, nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    vyrobce: Mapped[str | None] = mapped_column('výrobce', String(100), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidencePosuvneDvere(Base):
    __tablename__ = 'POSUVNÉ DVEŘE'
    __table_args__ = (
        _physical_room_fk(),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text("nextval('evidence.posuvne_dvere_fid_seq'::regclass)"))
    vyrobni_cislo: Mapped[str | None] = mapped_column('výrobní_číslo', String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    servisni_cislo: Mapped[int | None] = mapped_column('servisní_číslo', BigInteger, nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    vyrobce: Mapped[str | None] = mapped_column('výrobce', String(100), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceVodovodniUzly(Base):
    __tablename__ = 'vodovodni_uzly'
    __table_args__ = (
        CheckConstraint("typ IN ('vodoměr', 'šoupě', 'spoj', 'zdroj', 'redukční ventil', 'filtr', 'manometr')",
                        name='vodovodni_uzly_typ_check'),
        UniqueConstraint('node_id'),
        _pending_room_fk(),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".vodovodni_uzly_fid_seq\'::regclass)'))
    vetev: Mapped[str | None] = mapped_column('větev', String(30), nullable=True)
    popis: Mapped[str | None] = mapped_column(String(30), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, server_default=text('nextval(\'"evidence".vodovodni_uzly_node_id_seq\'::regclass)'))
    typ: Mapped[str] = mapped_column(String(20), nullable=False)
    otevreno: Mapped[bool | None] = mapped_column('otevřeno', Boolean, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue())
    vnitrni_rozvod: Mapped[bool | None] = mapped_column('vnitřní rozvod', Boolean, nullable=True)
    paterni_rozvod: Mapped[bool | None] = mapped_column('páteřní rozvod', Boolean, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)


class EvidenceBudovy(Base):
    __tablename__ = 'BUDOVY'
    __table_args__ = (
        UniqueConstraint('budova'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".budovy_fid_seq\'::regclass)'))
    budova: Mapped[str | None] = mapped_column(String(10), nullable=True)
    pocet_podlazi: Mapped[int | None] = mapped_column('počet_podlaží', Integer, nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceMarCpuAPrevodniky(Base):
    __tablename__ = 'MAR CPU a převodníky'
    __table_args__ = (
        ForeignKeyConstraint(['připojeno_v_racku'], ['evidence.RACKY.označení']),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".mar_cpu_a_prevodniky_fid_seq\'::regclass)'))
    oznaceni: Mapped[str | None] = mapped_column('označení', String, nullable=True)
    pripojeno_v_racku: Mapped[str | None] = mapped_column('připojeno_v_racku', String, nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)


class EvidenceVodovodniPotrubi(Base):
    __tablename__ = 'vodovodni_potrubi'
    delka: Mapped[float | None] = mapped_column(
        Float, Computed(PIPE_LENGTH_EXPRESSION, persisted=True)
    )
    __table_args__ = (
        _pending_room_fk(),
        CheckConstraint("stav_tuv IN ('dostupna', 'predpokladana', 'nedostupna')", name='vodovodni_potrubi_stav_tuv_check'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".vodovodni_potrubi_fid_seq\'::regclass)'))
    edge_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, server_default=text('nextval(\'"evidence".vodovodni_potrubi_edge_id_seq\'::regclass)'))
    start_node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    end_node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    vetev: Mapped[str | None] = mapped_column('větev', String, nullable=True)
    obousmer: Mapped[bool | None] = mapped_column('obousměr', Boolean, nullable=True)
    otevreno: Mapped[bool | None] = mapped_column('otevřeno', Boolean, nullable=True)
    dn: Mapped[int | None] = mapped_column('DN', BigInteger, nullable=True)
    material: Mapped[str | None] = mapped_column('materiál', String, nullable=True)
    popis: Mapped[str | None] = mapped_column(String, nullable=True)
    smer: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    bez_vody: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    stav_prutoku: Mapped[str | None] = mapped_column(String(20), nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue(), nullable=True)
    vnitrni_rozvod: Mapped[bool | None] = mapped_column('vnitřní rozvod', Boolean, nullable=True)
    paterni_rozvod: Mapped[bool | None] = mapped_column('páteřní rozvod', Boolean, nullable=True)
    pozarni_voda: Mapped[bool | None] = mapped_column('požární voda', Boolean, nullable=True)
    teplota: Mapped[str | None] = mapped_column(String(10), nullable=True)
    za_redukcnim_ventilem: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'))
    za_filtrem: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'))
    neovereno: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTILINESTRING', srid=3857, spatial_index=False), nullable=True)
    stav_tuv: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue())


class EvidencePlynovodGasnet(Base):
    __tablename__ = 'plynovod GASNET'
    __table_args__ = {'schema': 'evidence'}
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False)
    layer: Mapped[str | None] = mapped_column('Layer', String, nullable=True)
    subclasses: Mapped[str | None] = mapped_column('SubClasses', String, nullable=True)
    rawcodevalues: Mapped[str | None] = mapped_column('RawCodeValues', String, nullable=True)
    entityhandle: Mapped[str | None] = mapped_column('EntityHandle', String, nullable=True)
    ogr_style: Mapped[str | None] = mapped_column(String, nullable=True)
    color: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='LINESTRING', srid=3857, spatial_index=False), nullable=True)


class EvidenceHasiciPristroje(Base):
    __tablename__ = 'HASÍCÍ PŘÍSTROJE'
    __table_args__ = (
        _physical_room_fk(),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".hasici_pristroje_fid_seq\'::regclass)'))
    vyrobce: Mapped[str | None] = mapped_column('výrobce', String(15), nullable=True)
    druh: Mapped[str | None] = mapped_column(String(15), nullable=True)
    typ: Mapped[str | None] = mapped_column(String(10), nullable=True)
    vydatnost: Mapped[str | None] = mapped_column(String(10), nullable=True)
    vyrobni_cislo: Mapped[str | None] = mapped_column('výrobní_číslo', String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String(10), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(10), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(10), nullable=True)
    foto: Mapped[str | None] = mapped_column(Text, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)


class EvidenceRadiatory(Base):
    __tablename__ = 'RADIÁTORY'
    __table_args__ = (
        CheckConstraint('node_id_privod <> node_id_zpatecka', name='radiatory_privod_zpatecka_diff_chk'),
        _physical_room_fk(),
        ForeignKeyConstraint(['node_id_privod'], ['evidence.topeni_uzly.node_id'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['node_id_zpatecka'], ['evidence.topeni_uzly.node_id'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['topny_okruh'], ['evidence.TOPNE_OKRUHY.topny_okruh'], ondelete='SET NULL', onupdate='CASCADE'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".radiatory_fid_seq\'::regclass)'))
    mistnost: Mapped[str | None] = mapped_column('místnost', String(15), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(15), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(15), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed(ROOM_CODE_EXPRESSION, persisted=True), nullable=True)
    topny_okruh: Mapped[str | None] = mapped_column(Text, nullable=True)
    node_id_privod: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    node_id_zpatecka: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    bez_tepla: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceVodovodScvk(Base):
    __tablename__ = 'vodovod SČVK'
    __table_args__ = {'schema': 'evidence'}
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False)
    layer: Mapped[str | None] = mapped_column('Layer', String, nullable=True)
    subclasses: Mapped[str | None] = mapped_column('SubClasses', String, nullable=True)
    rawcodevalues: Mapped[str | None] = mapped_column('RawCodeValues', String, nullable=True)
    linetype: Mapped[str | None] = mapped_column('Linetype', String, nullable=True)
    entityhandle: Mapped[str | None] = mapped_column('EntityHandle', String, nullable=True)
    ogr_style: Mapped[str | None] = mapped_column(String, nullable=True)
    color: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='LINESTRING', srid=3857, spatial_index=False), nullable=True)


class EvidencePlynovod(Base):
    __tablename__ = 'plynovod'
    __table_args__ = (_pending_room_fk(), {'schema': 'evidence'})
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False)
    rozmer: Mapped[str | None] = mapped_column('rozměr', String, nullable=True)
    vetev: Mapped[str | None] = mapped_column('větev', String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue(), nullable=True)
    paterni_rozvod: Mapped[bool | None] = mapped_column('páteřní rozvod', Boolean, nullable=True)
    vnitrni_rozvod: Mapped[bool | None] = mapped_column('vnitřní rozvod', Boolean, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTILINESTRING', srid=3857, spatial_index=False), nullable=True)


class EvidenceTopeniUzly(Base):
    __tablename__ = 'topeni_uzly'
    __table_args__ = (
        _physical_room_fk('mistnost'),
        CheckConstraint("typ IN ('zdroj', 'zpátečka', 'šoupě', 'spoj', 'kalorimetr', 'bod_obratu')",
                        name='topeni_uzly_typ_check'),
        ForeignKeyConstraint(['topny_okruh'], ['evidence.TOPNE_OKRUHY.topny_okruh'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['zdroj_tepla_id'], ['evidence.ZDROJE_TEPLA.zdroj_tepla_id'], ondelete='SET NULL', onupdate='CASCADE'),
        UniqueConstraint('node_id'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".topeni_uzly_fid_seq\'::regclass)'))
    topny_okruh: Mapped[str | None] = mapped_column(Text, nullable=True)
    node_id: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default=text('nextval(\'"evidence".topeni_uzly_node_id_seq\'::regclass)'))
    typ: Mapped[str] = mapped_column(Text, nullable=False)
    otevreno: Mapped[bool | None] = mapped_column(Boolean, nullable=True, server_default=text('true'))
    budova: Mapped[str | None] = mapped_column(Text, nullable=True)
    patro: Mapped[str | None] = mapped_column(Text, nullable=True)
    mistnost: Mapped[str | None] = mapped_column(Text, nullable=True)
    zdroj_tepla_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    popis: Mapped[str | None] = mapped_column(String(100), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)


class EvidencePlynovodniPotrubi(Base):
    __tablename__ = 'plynovodni_potrubi'
    delka: Mapped[float | None] = mapped_column(
        Float, Computed(PIPE_LENGTH_EXPRESSION, persisted=True)
    )
    __table_args__ = (_pending_room_fk(), {'schema': 'evidence'})
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".plynovodni_potrubi_fid_seq\'::regclass)'))
    edge_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, server_default=text('nextval(\'"evidence".plynovodni_potrubi_edge_id_seq\'::regclass)'))
    start_node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    end_node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    vetev: Mapped[str | None] = mapped_column('větev', String, nullable=True)
    otevreno: Mapped[bool | None] = mapped_column('otevřeno', Boolean, nullable=True)
    dn: Mapped[int | None] = mapped_column('DN', BigInteger, nullable=True)
    material: Mapped[str | None] = mapped_column('materiál', String, nullable=True)
    popis: Mapped[str | None] = mapped_column(String, nullable=True)
    bez_plynu: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    stav_prutoku: Mapped[str | None] = mapped_column(String(20), nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue(), nullable=True)
    vnitrni_rozvod: Mapped[bool | None] = mapped_column('vnitřní rozvod', Boolean, nullable=True)
    paterni_rozvod: Mapped[bool | None] = mapped_column('páteřní rozvod', Boolean, nullable=True)
    neovereno: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTILINESTRING', srid=3857, spatial_index=False), nullable=True)


class EvidencePlynovodniUzly(Base):
    __tablename__ = 'plynovodni_uzly'
    __table_args__ = (
        CheckConstraint("typ IN ('zdroj', 'šoupě', 'spoj', 'plynoměr')", name='plynovodni_uzly_typ_check'),
        UniqueConstraint('node_id'),
        _pending_room_fk(),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".plynovodni_uzly_fid_seq\'::regclass)'))
    vetev: Mapped[str | None] = mapped_column('větev', String(30), nullable=True)
    popis: Mapped[str | None] = mapped_column(String(30), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, server_default=text('nextval(\'"evidence".plynovodni_uzly_node_id_seq\'::regclass)'))
    typ: Mapped[str | None] = mapped_column(String(20), nullable=True)
    otevreno: Mapped[bool | None] = mapped_column('otevřeno', Boolean, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue())
    vnitrni_rozvod: Mapped[bool | None] = mapped_column('vnitřní rozvod', Boolean, nullable=True)
    paterni_rozvod: Mapped[bool | None] = mapped_column('páteřní rozvod', Boolean, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)


class EvidenceElektrickeKotle(Base):
    __tablename__ = 'ELEKTRICKÉ KOTLE'
    __table_args__ = (
        _pending_room_fk(),
        ForeignKeyConstraint(['zdroj_tepla_id'], ['evidence.ZDROJE_TEPLA.zdroj_tepla_id'], ondelete='SET NULL', onupdate='CASCADE'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".elektricke_kotle_fid_seq\'::regclass)'))
    vyrobce: Mapped[str | None] = mapped_column('výrobce', String(15), nullable=True)
    druh: Mapped[str | None] = mapped_column(String(15), nullable=True)
    typ: Mapped[str | None] = mapped_column(String(30), nullable=True)
    vyrobni_cislo: Mapped[str | None] = mapped_column('výrobní_číslo', String, nullable=True)
    vykon: Mapped[Decimal | None] = mapped_column('výkon', Numeric, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String(10), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(10), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(10), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue(), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    bez_elektriny: Mapped[bool | None] = mapped_column(Boolean, nullable=True, server_default=text('true'))
    zdroj_tepla_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)

class EvidenceVodomeryIdentifikaceSync(Base):
    __tablename__ = 'vodomery_identifikace_sync'
    __table_args__ = {'schema': 'evidence'}
    source_name: Mapped[str] = mapped_column(String(64), primary_key=True, nullable=False)
    revision: Mapped[int] = mapped_column(BigInteger, nullable=False)
    last_attempt_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_success_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    last_error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    accepted_key_count: Mapped[int] = mapped_column(BigInteger, nullable=False)
    accepted_key_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)


class EvidenceHydranty(Base):
    __tablename__ = 'HYDRANTY'
    __table_args__ = (
        _pending_room_fk(),
        ForeignKeyConstraint(['node_id'], ['evidence.vodovodni_uzly.node_id'], ondelete='RESTRICT', onupdate='CASCADE'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".hydranty_fid_seq\'::regclass)'))
    cislo: Mapped[int | None] = mapped_column('číslo', Integer, nullable=True)
    prumer_hubice_v_mm: Mapped[int | None] = mapped_column('průměr_hubice_v_mm', Integer, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String(10), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(10), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(10), nullable=True)
    typ: Mapped[str | None] = mapped_column(String(5), nullable=True)
    foto: Mapped[str | None] = mapped_column(Text, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, server_default=FetchedValue(), server_onupdate=FetchedValue(), nullable=True)
    bez_vody: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))
    node_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceHromosvody(Base):
    __tablename__ = "HROMOSVODY"
    __table_args__ = {"schema": "evidence"}

    fid: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, nullable=False,
        server_default=text("nextval('evidence.hromosvody_fid_seq'::regclass)"),
    )
    geometry: Mapped[WKBElement | None] = mapped_column(
        Geometry(geometry_type="MULTILINESTRING", srid=3857, spatial_index=False),
        nullable=True,
    )
    budova: Mapped[str | None] = mapped_column(String, nullable=True)


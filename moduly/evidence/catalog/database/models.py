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
    BigInteger, Boolean, Computed, Date, DateTime, Float, ForeignKeyConstraint,
    Identity, Integer, Numeric, REAL, String, Text, Unicode, UniqueConstraint, text,
)
from sqlalchemy.dialects.postgresql import DOUBLE_PRECISION
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column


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


class EvidenceVzt(Base):
    __tablename__ = 'VZT'
    __table_args__ = (
        ForeignKeyConstraint(['node_id_privod'], ['evidence.topeni_uzly.node_id']),
        ForeignKeyConstraint(['node_id_zpatecka'], ['evidence.topeni_uzly.node_id']),
        ForeignKeyConstraint(['topny_okruh'], ['evidence.TOPNE_OKRUHY.topny_okruh']),
        ForeignKeyConstraint(['mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id']),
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    topny_okruh: Mapped[str | None] = mapped_column(Text, nullable=True)
    node_id_privod: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    node_id_zpatecka: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    bez_tepla: Mapped[bool | None] = mapped_column(Boolean, nullable=True, server_default=text('true'))
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTIPOLYGON', srid=3857, spatial_index=False), nullable=True)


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
        ForeignKeyConstraint(['mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id']),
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    bez_plynu: Mapped[bool | None] = mapped_column(Boolean, nullable=True, server_default=text('true'))
    zdroj_tepla_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceMistnosti(Base):
    __tablename__ = 'MÍSTNOSTI'
    __table_args__ = (
        ForeignKeyConstraint(['budova'], ['evidence.BUDOVY.budova']),
        UniqueConstraint('mistnost_id'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".mistnosti_fid_seq\'::regclass)'))
    mistnost: Mapped[str | None] = mapped_column('místnost', String(80), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(80), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(10), nullable=True)
    najemce: Mapped[str | None] = mapped_column('nájemce', String(35), nullable=True)
    popis: Mapped[str | None] = mapped_column(String, nullable=True)
    plocha: Mapped[float | None] = mapped_column(REAL, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTIPOLYGON', srid=3857, spatial_index=False), nullable=True)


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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    dokumenty: Mapped[str | None] = mapped_column(Text, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceMarSkrine(Base):
    __tablename__ = 'MAR SKŘÍNĚ'
    __table_args__ = (
        ForeignKeyConstraint(['mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id']),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".mar_skrine_fid_seq\'::regclass)'))
    mistnost: Mapped[str | None] = mapped_column('místnost', String(15), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(15), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(15), nullable=True)
    oznaceni: Mapped[str | None] = mapped_column('označení', String(15), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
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
        ForeignKeyConstraint(['mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id']),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".dvere_fid_seq\'::regclass)'))
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    pozarni_odolnost: Mapped[str | None] = mapped_column('požární odolnost', String(50), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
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
    __table_args__ = (
        ForeignKeyConstraint(['mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id']),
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceSpalinoveCesty(Base):
    __tablename__ = 'SPALINOVÉ CESTY'
    __table_args__ = (
        ForeignKeyConstraint(['mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id']),
        UniqueConstraint('spalinova_cesta_id'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".spalinove_cesty_fid_seq\'::regclass)'))
    mistnost: Mapped[str | None] = mapped_column('místnost', String(15), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(15), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(5), nullable=True)
    spalinova_cesta_id: Mapped[str | None] = mapped_column(String(10), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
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
    __table_args__ = (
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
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
        ForeignKeyConstraint(['mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id']),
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)
    oznaceni: Mapped[str | None] = mapped_column('označení', String(20), nullable=True)


class EvidenceTopneOkruhy(Base):
    __tablename__ = 'TOPNE_OKRUHY'
    __table_args__ = (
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
        ForeignKeyConstraint(['mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id']),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".rozvodove_skrine_fid_seq\'::regclass)'))
    mistnost: Mapped[str | None] = mapped_column('místnost', String(15), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(15), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(15), nullable=True)
    oznaceni: Mapped[str | None] = mapped_column('označení', String(15), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceSekcniVrata(Base):
    __tablename__ = 'SEKČNÍ VRATA'
    __table_args__ = (
        ForeignKeyConstraint(['mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id']),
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POLYGON', srid=3857, spatial_index=False), nullable=True)


class EvidenceVodovodniUzly(Base):
    __tablename__ = 'vodovodni_uzly'
    __table_args__ = (
        UniqueConstraint('node_id'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".vodovodni_uzly_fid_seq\'::regclass)'))
    vetev: Mapped[str | None] = mapped_column('větev', String(30), nullable=True)
    popis: Mapped[str | None] = mapped_column(String(30), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, server_default=text('nextval(\'"evidence".vodovodni_uzly_node_id_seq\'::regclass)'))
    typ: Mapped[str | None] = mapped_column(String(20), nullable=True)
    otevreno: Mapped[bool | None] = mapped_column('otevřeno', Boolean, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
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
    __table_args__ = {'schema': 'evidence'}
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    vnitrni_rozvod: Mapped[bool | None] = mapped_column('vnitřní rozvod', Boolean, nullable=True)
    paterni_rozvod: Mapped[bool | None] = mapped_column('páteřní rozvod', Boolean, nullable=True)
    pozarni_voda: Mapped[bool | None] = mapped_column('požární voda', Boolean, nullable=True)
    teplota: Mapped[str | None] = mapped_column(String(10), nullable=True)
    za_redukcnim_ventilem: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'))
    za_filtrem: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'))
    neovereno: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTILINESTRING', srid=3857, spatial_index=False), nullable=True)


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
        ForeignKeyConstraint(['mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id']),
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)


class EvidenceRadiatory(Base):
    __tablename__ = 'RADIÁTORY'
    __table_args__ = (
        ForeignKeyConstraint(['mistnost_id'], ['evidence.MÍSTNOSTI.mistnost_id']),
        ForeignKeyConstraint(['node_id_privod'], ['evidence.topeni_uzly.node_id'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['node_id_zpatecka'], ['evidence.topeni_uzly.node_id'], ondelete='SET NULL', onupdate='CASCADE'),
        ForeignKeyConstraint(['topny_okruh'], ['evidence.TOPNE_OKRUHY.topny_okruh'], ondelete='SET NULL', onupdate='CASCADE'),
        {'schema': 'evidence'},
    )
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"evidence".radiatory_fid_seq\'::regclass)'))
    mistnost: Mapped[str | None] = mapped_column('místnost', String(15), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(15), nullable=True)
    budova: Mapped[str | None] = mapped_column(String(15), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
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
    __table_args__ = {'schema': 'evidence'}
    fid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False)
    rozmer: Mapped[str | None] = mapped_column('rozměr', String, nullable=True)
    vetev: Mapped[str | None] = mapped_column('větev', String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column('místnost', String, nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    paterni_rozvod: Mapped[bool | None] = mapped_column('páteřní rozvod', Boolean, nullable=True)
    vnitrni_rozvod: Mapped[bool | None] = mapped_column('vnitřní rozvod', Boolean, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTILINESTRING', srid=3857, spatial_index=False), nullable=True)


class EvidenceTopeniUzly(Base):
    __tablename__ = 'topeni_uzly'
    __table_args__ = (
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
    __table_args__ = {'schema': 'evidence'}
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    vnitrni_rozvod: Mapped[bool | None] = mapped_column('vnitřní rozvod', Boolean, nullable=True)
    paterni_rozvod: Mapped[bool | None] = mapped_column('páteřní rozvod', Boolean, nullable=True)
    neovereno: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='MULTILINESTRING', srid=3857, spatial_index=False), nullable=True)


class EvidencePlynovodniUzly(Base):
    __tablename__ = 'plynovodni_uzly'
    __table_args__ = (
        UniqueConstraint('node_id'),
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
    vnitrni_rozvod: Mapped[bool | None] = mapped_column('vnitřní rozvod', Boolean, nullable=True)
    paterni_rozvod: Mapped[bool | None] = mapped_column('páteřní rozvod', Boolean, nullable=True)
    geom: Mapped[WKBElement | None] = mapped_column(Geometry(geometry_type='POINT', srid=3857, spatial_index=False), nullable=True)


class EvidenceElektrickeKotle(Base):
    __tablename__ = 'ELEKTRICKÉ KOTLE'
    __table_args__ = (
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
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
    mistnost_id: Mapped[str | None] = mapped_column(Text, Computed('((budova)::text || ("místnost")::text)', persisted=True), nullable=True)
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


"""Static SQLAlchemy 2.0 mappings of existing postgres mssql tables.

Generated from the read-only 2026-10-20 catalog snapshot. Importing this
module does not create or alter database objects.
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



class ForeignZarizeniElektromery(Base):
    __tablename__ = 'Zarizeni_elektromery'
    __table_args__ = {'schema': 'mssql'}
    fid: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    identifikace: Mapped[str | None] = mapped_column(String(250), nullable=True)
    seriove_cislo: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    softlink_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    ean: Mapped[int | None] = mapped_column('EAN', BigInteger, nullable=True)
    pozice: Mapped[str | None] = mapped_column(String(250), nullable=True)
    podruzny: Mapped[str | None] = mapped_column(String(250), nullable=True)
    mistnost: Mapped[str | None] = mapped_column(String(250), nullable=True)
    umisteni: Mapped[str | None] = mapped_column(String(250), nullable=True)
    napaji: Mapped[str | None] = mapped_column(String(250), nullable=True)
    koncovy_odberatel: Mapped[str | None] = mapped_column(String(250), nullable=True)
    platnost_cejchu: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    jistic: Mapped[str | None] = mapped_column(String(250), nullable=True)
    typ_merice: Mapped[str | None] = mapped_column(String(250), nullable=True)
    rozvadec: Mapped[str | None] = mapped_column(String(250), nullable=True)
    typ_tarifu: Mapped[str | None] = mapped_column(String(250), nullable=True)
    platnost_od: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    platnost_do: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    plomb: Mapped[str | None] = mapped_column(String(250), nullable=True)
    mis_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    met_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    foto: Mapped[str | None] = mapped_column(String(550), nullable=True)

    @declared_attr.directive
    def __mapper_args__(cls):
        # Mapper identity only; the database does not enforce a primary key.
        return {'primary_key': [cls.fid]}


class ForeignZarizeniKalorimetry(Base):
    __tablename__ = 'Zarizeni_kalorimetry'
    __table_args__ = {'schema': 'mssql'}
    fid: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    identifikace: Mapped[str | None] = mapped_column(String(250), nullable=True)
    seriove_cislo: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    mbus: Mapped[int | None] = mapped_column('MBUS', BigInteger, nullable=True)
    objekt: Mapped[str | None] = mapped_column(String(250), nullable=True)
    mistnost: Mapped[str | None] = mapped_column(String(250), nullable=True)
    umisteni: Mapped[str | None] = mapped_column(String(250), nullable=True)
    napaji: Mapped[str | None] = mapped_column(String(250), nullable=True)
    zdroj: Mapped[str | None] = mapped_column(String(250), nullable=True)
    zdroj_mereni: Mapped[str | None] = mapped_column(String(250), nullable=True)
    koncovy_odberatel: Mapped[str | None] = mapped_column(String(250), nullable=True)
    platnost_cejchu: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(10), nullable=True)
    poznamka_kalorimetry: Mapped[str | None] = mapped_column(String(250), nullable=True)
    foto: Mapped[str | None] = mapped_column(String(550), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

    @declared_attr.directive
    def __mapper_args__(cls):
        # Mapper identity only; the database does not enforce a primary key.
        return {'primary_key': [cls.fid]}


class ForeignZarizeniManometry(Base):
    __tablename__ = 'Zarizeni_manometry'
    __table_args__ = {'schema': 'mssql'}
    fid: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    seriove_cislo: Mapped[str | None] = mapped_column(String, nullable=True)
    identifikace: Mapped[str | None] = mapped_column(String(250), nullable=True)
    objekt: Mapped[str | None] = mapped_column(String(10), nullable=True)
    mistnost: Mapped[str | None] = mapped_column(String(10), nullable=True)
    foto: Mapped[str | None] = mapped_column(String(550), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(10), nullable=True)
    vetev: Mapped[str | None] = mapped_column(String(30), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

    @declared_attr.directive
    def __mapper_args__(cls):
        # Mapper identity only; the database does not enforce a primary key.
        return {'primary_key': [cls.fid]}


class ForeignZarizeniPlynomery(Base):
    __tablename__ = 'Zarizeni_plynomery'
    __table_args__ = {'schema': 'mssql'}
    fid: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    identifikace: Mapped[str | None] = mapped_column(String(250), nullable=True)
    seriove_cislo: Mapped[str | None] = mapped_column(String(250), nullable=True)
    mbus: Mapped[str | None] = mapped_column('MBUS', String(250), nullable=True)
    pozice: Mapped[str | None] = mapped_column(String(250), nullable=True)
    podruzny: Mapped[str | None] = mapped_column(String(250), nullable=True)
    mistnost: Mapped[str | None] = mapped_column(String(250), nullable=True)
    objekt: Mapped[str | None] = mapped_column(String(50), nullable=True)
    umisteni: Mapped[str | None] = mapped_column(String(250), nullable=True)
    napaji: Mapped[str | None] = mapped_column(String(250), nullable=True)
    koncovy_odberatel: Mapped[str | None] = mapped_column(String(250), nullable=True)
    platnost_cejchu: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    poznamka_plynomery: Mapped[str | None] = mapped_column(String(250), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(10), nullable=True)
    foto: Mapped[str | None] = mapped_column(String(550), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

    @declared_attr.directive
    def __mapper_args__(cls):
        # Mapper identity only; the database does not enforce a primary key.
        return {'primary_key': [cls.fid]}


class ForeignZarizeniVodomery(Base):
    __tablename__ = 'Zarizeni_vodomery'
    __table_args__ = {'schema': 'mssql'}
    fid: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    identifikace: Mapped[str | None] = mapped_column(String(250), nullable=True)
    seriove_cislo: Mapped[str | None] = mapped_column(String(250), nullable=True)
    mbus: Mapped[str | None] = mapped_column('MBUS', String(250), nullable=True)
    pozice: Mapped[str | None] = mapped_column(String(250), nullable=True)
    podruzny: Mapped[str | None] = mapped_column(String(250), nullable=True)
    mistnost: Mapped[str | None] = mapped_column(String(250), nullable=True)
    objekt: Mapped[str | None] = mapped_column(String(50), nullable=True)
    umisteni: Mapped[str | None] = mapped_column(String(250), nullable=True)
    napaji: Mapped[str | None] = mapped_column(String(250), nullable=True)
    koncovy_odberatel: Mapped[str | None] = mapped_column(String(250), nullable=True)
    platnost_cejchu: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    redukcni_ventil: Mapped[str | None] = mapped_column(String(250), nullable=True)
    filtr: Mapped[str | None] = mapped_column(String(250), nullable=True)
    poznamka_vodomery: Mapped[str | None] = mapped_column(String(250), nullable=True)
    patro: Mapped[str | None] = mapped_column(String(10), nullable=True)
    foto: Mapped[str | None] = mapped_column(String(550), nullable=True)
    vetev: Mapped[str | None] = mapped_column(String(100), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

    @declared_attr.directive
    def __mapper_args__(cls):
        # Mapper identity only; the database does not enforce a primary key.
        return {'primary_key': [cls.fid]}


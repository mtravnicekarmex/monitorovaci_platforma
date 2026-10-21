"""Static SQLAlchemy 2.0 mappings of existing mssql dbo tables.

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
from sqlalchemy.dialects.mssql import DATE as MSSQL_DATE
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column


class Base(DeclarativeBase):
    pass



class SourceMereniElektro(Base):
    __tablename__ = 'Mereni_Elektro'
    __table_args__ = {'schema': 'dbo'}
    recid: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1), nullable=False)
    identifikace: Mapped[str | None] = mapped_column(String(250, collation='Czech_CI_AS'), nullable=True)
    seriove_cislo: Mapped[int | None] = mapped_column(Integer, nullable=True)
    spotreba_t1: Mapped[float | None] = mapped_column('spotreba_T1', Float, nullable=True)
    spotreba_t2: Mapped[float | None] = mapped_column('spotreba_T2', Float, nullable=True)
    platne: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    datum: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)

    @declared_attr.directive
    def __mapper_args__(cls):
        # Mapper identity only; the database does not enforce a primary key.
        return {'primary_key': [cls.recid]}


class SourceXMereniElektroArchivPuvodni(Base):
    __tablename__ = 'x_Mereni_Elektro_archiv_puvodni'
    __table_args__ = {'schema': 'dbo'}
    recid: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1), nullable=False)
    identifikace: Mapped[str | None] = mapped_column(String(250, collation='Czech_CI_AS'), nullable=True)
    seriove_cislo: Mapped[int | None] = mapped_column(Integer, nullable=True)
    spotreba_t1: Mapped[float | None] = mapped_column('spotreba_T1', Float, nullable=True)
    spotreba_t2: Mapped[float | None] = mapped_column('spotreba_T2', Float, nullable=True)
    platne: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    datum: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)

    @declared_attr.directive
    def __mapper_args__(cls):
        # Mapper identity only; the database does not enforce a primary key.
        return {'primary_key': [cls.recid]}


class SourceXMistaElektro(Base):
    __tablename__ = 'x_Mista_Elektro'
    __table_args__ = {'schema': 'dbo'}
    identifikace: Mapped[str] = mapped_column(String(250, collation='Czech_CI_AS'), primary_key=True, nullable=False)
    cislo: Mapped[int | None] = mapped_column('Cislo', BigInteger, nullable=True)
    softlink_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    ean: Mapped[int | None] = mapped_column('EAN', BigInteger, nullable=True)
    nazev: Mapped[str | None] = mapped_column('Nazev', String(250, collation='Czech_CI_AS'), nullable=True)
    podruzny: Mapped[str | None] = mapped_column(String(250, collation='Czech_CI_AS'), nullable=True)
    spotreba: Mapped[str | None] = mapped_column('Spotreba', String(250, collation='Czech_CI_AS'), nullable=True)
    mistnost: Mapped[str | None] = mapped_column(String(250, collation='Czech_CI_AS'), nullable=True)
    objekt: Mapped[str | None] = mapped_column(String(250, collation='Czech_CI_AS'), nullable=True)
    umisteni: Mapped[str | None] = mapped_column('Umisteni', String(250, collation='Czech_CI_AS'), nullable=True)
    odberatel: Mapped[str | None] = mapped_column('Odberatel', String(250, collation='Czech_CI_AS'), nullable=True)
    platnost_cejchu: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    poznamka: Mapped[str | None] = mapped_column('Poznamka', String(250, collation='Czech_CI_AS'), nullable=True)
    typ: Mapped[str | None] = mapped_column(String(250, collation='Czech_CI_AS'), nullable=True)
    rozvadec: Mapped[str | None] = mapped_column('Rozvadec', String(250, collation='Czech_CI_AS'), nullable=True)
    datum: Mapped[date | None] = mapped_column('Datum', MSSQL_DATE, nullable=True)
    oznaceni: Mapped[str | None] = mapped_column('Oznaceni', String(100, collation='Czech_CI_AS'), nullable=True)
    typ_tarifu: Mapped[str | None] = mapped_column(String(10, collation='Czech_CI_AS'), nullable=True)
    platnost_od: Mapped[date | None] = mapped_column(MSSQL_DATE, nullable=True)
    platnost_do: Mapped[date | None] = mapped_column(MSSQL_DATE, nullable=True)
    plomb: Mapped[str | None] = mapped_column(String(10, collation='Czech_CI_AS'), nullable=True)
    mis_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    met_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)


class SourceXMistaElektroPuvodni(Base):
    __tablename__ = 'x_Mista_Elektro_puvodni'
    __table_args__ = {'schema': 'dbo'}
    identifikace: Mapped[str] = mapped_column(String(250, collation='Czech_CI_AS'), primary_key=True, nullable=False)
    nazev: Mapped[str | None] = mapped_column('Nazev', Unicode(500, collation='Czech_CI_AS'), nullable=True)
    umisteni: Mapped[str | None] = mapped_column('Umisteni', Unicode(500, collation='Czech_CI_AS'), nullable=True)
    cislo: Mapped[str | None] = mapped_column('Cislo', Unicode(50, collation='Czech_CI_AS'), nullable=True)
    ean: Mapped[str | None] = mapped_column('EAN', String(18, collation='Czech_CI_AS'), nullable=True)
    oznaceni: Mapped[str | None] = mapped_column('Oznaceni', Unicode(500, collation='Czech_CI_AS'), nullable=True)
    rozvadec: Mapped[str | None] = mapped_column('Rozvadec', Unicode(100, collation='Czech_CI_AS'), nullable=True)
    datum: Mapped[date | None] = mapped_column('Datum', MSSQL_DATE, nullable=True)
    odberatel: Mapped[str | None] = mapped_column('Odberatel', Unicode(100, collation='Czech_CI_AS'), nullable=True)
    spotreba: Mapped[str | None] = mapped_column('Spotreba', Unicode(100, collation='Czech_CI_AS'), nullable=True)
    poznamka: Mapped[str | None] = mapped_column('Poznamka', Unicode(500, collation='Czech_CI_AS'), nullable=True)


class SourceXMistaVoda(Base):
    __tablename__ = 'x_Mista_Voda'
    __table_args__ = {'schema': 'dbo'}
    identifikace: Mapped[str] = mapped_column(String(250, collation='Czech_CI_AS'), primary_key=True, nullable=False)
    vyrobnicislo: Mapped[str | None] = mapped_column('VyrobniCislo', String(250, collation='Czech_CI_AS'), nullable=True)
    vyrobnicislomodulu: Mapped[str] = mapped_column('VyrobniCisloModulu', String(250, collation='Czech_CI_AS'), nullable=False)
    oznaceni: Mapped[str | None] = mapped_column('Oznaceni', String(250, collation='Czech_CI_AS'), nullable=True)
    podruzny: Mapped[str | None] = mapped_column(String(250, collation='Czech_CI_AS'), nullable=True)
    mistnost: Mapped[str | None] = mapped_column(String(250, collation='Czech_CI_AS'), nullable=True)
    objekt: Mapped[str | None] = mapped_column(String(50, collation='Czech_CI_AS'), nullable=True)
    umisteni: Mapped[str | None] = mapped_column('Umisteni', String(250, collation='Czech_CI_AS'), nullable=True)
    spotreba: Mapped[str | None] = mapped_column('Spotreba', String(250, collation='Czech_CI_AS'), nullable=True)
    odberatel: Mapped[str | None] = mapped_column('Odberatel', String(250, collation='Czech_CI_AS'), nullable=True)
    platnost_cejchu: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    redukcni_ventil: Mapped[str | None] = mapped_column(String(250, collation='Czech_CI_AS'), nullable=True)
    filtr: Mapped[str | None] = mapped_column(String(250, collation='Czech_CI_AS'), nullable=True)
    poznamka: Mapped[str | None] = mapped_column('Poznamka', String(250, collation='Czech_CI_AS'), nullable=True)
    datum: Mapped[date | None] = mapped_column('Datum', MSSQL_DATE, nullable=True)
    redukce: Mapped[str | None] = mapped_column('Redukce', String(100, collation='Czech_CI_AS'), nullable=True)


class SourceXMistaVodaPuvodni(Base):
    __tablename__ = 'x_Mista_Voda_puvodni'
    __table_args__ = {'schema': 'dbo'}
    identifikace: Mapped[str] = mapped_column(String(250, collation='Czech_CI_AS'), primary_key=True, nullable=False)
    oznaceni: Mapped[str | None] = mapped_column('Oznaceni', Unicode(500, collation='Czech_CI_AS'), nullable=True)
    vyrobnicislo: Mapped[str | None] = mapped_column('VyrobniCislo', Unicode(500, collation='Czech_CI_AS'), nullable=True)
    vyrobnicislomodulu: Mapped[str | None] = mapped_column('VyrobniCisloModulu', Unicode(500, collation='Czech_CI_AS'), nullable=True)
    umisteni: Mapped[str | None] = mapped_column('Umisteni', Unicode(500, collation='Czech_CI_AS'), nullable=True)
    datum: Mapped[date | None] = mapped_column('Datum', MSSQL_DATE, nullable=True)
    redukce: Mapped[str | None] = mapped_column('Redukce', Unicode(100, collation='Czech_CI_AS'), nullable=True)
    spotreba: Mapped[str | None] = mapped_column('Spotreba', Unicode(100, collation='Czech_CI_AS'), nullable=True)
    odberatel: Mapped[str | None] = mapped_column('Odberatel', Unicode(100, collation='Czech_CI_AS'), nullable=True)
    poznamka: Mapped[str | None] = mapped_column('Poznamka', Unicode(500, collation='Czech_CI_AS'), nullable=True)


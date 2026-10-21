"""SQLAlchemy 2.0 mappings for the two evidence roller-door tables.

These classes describe existing PostgreSQL tables; importing them does not
create or alter database objects.
"""

from __future__ import annotations

from geoalchemy2 import Geometry
from geoalchemy2.elements import WKBElement
from sqlalchemy import BigInteger, Computed, ForeignKey, String, Text, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


_ROOM_KEY = Computed('budova::text || "místnost"::text', persisted=True)


class RychlobezneRolety(Base):
    __tablename__ = "RYCHLOBĚŽNÉ ROLETY"
    __table_args__ = {"schema": "evidence"}

    fid: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=False,
        server_default=text("nextval('evidence.rychlobezne_rolety_fid_seq'::regclass)"),
    )
    vyrobni_cislo: Mapped[str | None] = mapped_column("výrobní_číslo", String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column("místnost", String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    servisni_cislo: Mapped[int | None] = mapped_column("servisní_číslo", BigInteger, nullable=True)
    typ: Mapped[str | None] = mapped_column(String(20), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    vyrobce: Mapped[str | None] = mapped_column("výrobce", String(20), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(
        Text, _ROOM_KEY, ForeignKey("evidence.MÍSTNOSTI.mistnost_id"), nullable=True
    )
    geom: Mapped[WKBElement | None] = mapped_column(
        Geometry(geometry_type="POLYGON", srid=3857, spatial_index=False), nullable=True
    )


class PozarniRolety(Base):
    __tablename__ = "POŽÁRNÍ ROLETY"
    __table_args__ = {"schema": "evidence"}

    fid: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=False,
        server_default=text("nextval('evidence.pozarni_rolety_fid_seq'::regclass)"),
    )
    geom: Mapped[WKBElement | None] = mapped_column(
        Geometry(geometry_type="POLYGON", srid=3857, spatial_index=False), nullable=True
    )
    vyrobni_cislo: Mapped[str | None] = mapped_column("výrobní_číslo", String, nullable=True)
    mistnost: Mapped[str | None] = mapped_column("místnost", String, nullable=True)
    patro: Mapped[str | None] = mapped_column(String, nullable=True)
    budova: Mapped[str | None] = mapped_column(String, nullable=True)
    servisni_cislo: Mapped[int | None] = mapped_column("servisní_číslo", BigInteger, nullable=True)
    typ: Mapped[str | None] = mapped_column(String(20), nullable=True)
    foto: Mapped[str | None] = mapped_column(String, nullable=True)
    vyrobce: Mapped[str | None] = mapped_column("výrobce", String(20), nullable=True)
    pozarni_odolnost: Mapped[str | None] = mapped_column("požární odolnost", String(50), nullable=True)
    mistnost_id: Mapped[str | None] = mapped_column(
        Text, Computed('budova::text || "místnost"::text', persisted=True),
        ForeignKey("evidence.MÍSTNOSTI.mistnost_id"), nullable=True,
    )

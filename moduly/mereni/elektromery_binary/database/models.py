"""Static SQLAlchemy 2.0 mappings of existing postgres dbo tables.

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



class BinaryElektromeryBinaryImportState(Base):
    __tablename__ = 'elektromery_binary_import_state'
    __table_args__ = {'schema': 'dbo'}
    source_key: Mapped[str] = mapped_column(String(100), primary_key=True, nullable=False)
    last_sample_index: Mapped[int] = mapped_column(BigInteger, nullable=False, server_default=text("'-1'::integer"))
    last_byte_size: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    last_mtime: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    last_imported_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    last_status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))


class BinaryMereniElektromeryBinary(Base):
    __tablename__ = 'Mereni_elektromery_BINARY'
    __table_args__ = {'schema': 'dbo'}
    recid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"dbo"."Mereni_elektromery_BINARY_recid_seq"\'::regclass)'))
    source_key: Mapped[str] = mapped_column(String(100), nullable=False)
    sample_index: Mapped[int] = mapped_column(BigInteger, nullable=False)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    seriove_cislo: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    delta: Mapped[float] = mapped_column(DOUBLE_PRECISION, nullable=False)
    source_file: Mapped[str] = mapped_column(String(255), nullable=False)
    source_byte_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    source_mtime: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    imported_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))
    source_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    time_utc: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    time_basis: Mapped[str | None] = mapped_column(String(40), nullable=True)
    source_timezone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source_utc_offset_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    time_fold: Mapped[int | None] = mapped_column(Integer, nullable=True)
    timestamp_position: Mapped[str | None] = mapped_column(String(20), nullable=True)


class BinaryElektromeryBinarySourceConfigs(Base):
    __tablename__ = 'elektromery_binary_source_configs'
    __table_args__ = (
        UniqueConstraint('source_name'),
        {'schema': 'dbo'},
    )
    source_key: Mapped[str] = mapped_column(String(100), primary_key=True, nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    seriove_cislo: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    first_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    timestamp_offset_minutes: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))
    interval_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    source_name: Mapped[str] = mapped_column(String(20), nullable=False)
    double_format: Mapped[str] = mapped_column(String(10), nullable=False, server_default=text("'<d'::character varying"))
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))
    time_basis: Mapped[str] = mapped_column(String(40), nullable=False, server_default=text("'FIXED_OFFSET'::character varying"))
    source_timezone: Mapped[str] = mapped_column(String(64), nullable=False, server_default=text("'+01:00'::character varying"))
    source_utc_offset_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    timestamp_position: Mapped[str] = mapped_column(String(20), nullable=False, server_default=text("'start'::character varying"))
    time_fold: Mapped[int | None] = mapped_column(Integer, nullable=True)


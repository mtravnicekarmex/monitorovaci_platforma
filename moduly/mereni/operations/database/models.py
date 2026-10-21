"""Static SQLAlchemy 2.0 mappings of existing postgres monitoring tables.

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



class MonitoringVodomeryGapTerminalDeltaRepairAudit(Base):
    __tablename__ = 'vodomery_gap_terminal_delta_repair_audit'
    __table_args__ = {'schema': 'monitoring'}
    repair_batch: Mapped[datetime] = mapped_column(DateTime(timezone=False), primary_key=True, nullable=False)
    row_id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    zdroj: Mapped[str] = mapped_column(String(20), nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    prev_row_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    prev_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    prev_objem: Mapped[float | None] = mapped_column(DOUBLE_PRECISION, nullable=True)
    current_objem: Mapped[float] = mapped_column(DOUBLE_PRECISION, nullable=False)
    old_delta: Mapped[float | None] = mapped_column(DOUBLE_PRECISION, nullable=True)
    new_delta: Mapped[float] = mapped_column(DOUBLE_PRECISION, nullable=False)
    old_nocni_odber: Mapped[bool] = mapped_column(Boolean, nullable=False)
    new_nocni_odber: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))


class MonitoringPlynomeryGapTerminalDeltaRepairAudit(Base):
    __tablename__ = 'plynomery_gap_terminal_delta_repair_audit'
    __table_args__ = {'schema': 'monitoring'}
    repair_batch: Mapped[datetime] = mapped_column(DateTime(timezone=False), primary_key=True, nullable=False)
    row_id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    zdroj: Mapped[str] = mapped_column(String(20), nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    prev_row_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    prev_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    prev_objem: Mapped[float | None] = mapped_column(DOUBLE_PRECISION, nullable=True)
    current_objem: Mapped[float] = mapped_column(DOUBLE_PRECISION, nullable=False)
    old_delta: Mapped[float | None] = mapped_column(DOUBLE_PRECISION, nullable=True)
    new_delta: Mapped[float] = mapped_column(DOUBLE_PRECISION, nullable=False)
    old_nocni_odber: Mapped[bool] = mapped_column(Boolean, nullable=False)
    new_nocni_odber: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))


class MonitoringKalorimetryImportState(Base):
    __tablename__ = 'kalorimetry_import_state'
    __table_args__ = {'schema': 'monitoring'}
    zdroj: Mapped[str] = mapped_column(String(20), primary_key=True, nullable=False)
    last_source_recid: Mapped[int] = mapped_column(BigInteger, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))


class MonitoringElektromerySoftlinkGapDeltaRepairAudit(Base):
    __tablename__ = 'elektromery_softlink_gap_delta_repair_audit'
    __table_args__ = {'schema': 'monitoring'}
    audit_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"monitoring".elektromery_softlink_gap_delta_repair_audit_audit_id_seq\'::regclass)'))
    repair_batch: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))
    measurement_id: Mapped[int] = mapped_column(Integer, nullable=False)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    zdroj: Mapped[str] = mapped_column(String(20), nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    prev_measurement_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    prev_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    prev_objem: Mapped[float | None] = mapped_column(DOUBLE_PRECISION, nullable=True)
    objem: Mapped[float | None] = mapped_column(DOUBLE_PRECISION, nullable=True)
    interval_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    slot_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    old_delta: Mapped[float | None] = mapped_column(DOUBLE_PRECISION, nullable=True)
    new_delta: Mapped[float | None] = mapped_column(DOUBLE_PRECISION, nullable=True)
    old_nocni_odber: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    new_nocni_odber: Mapped[bool | None] = mapped_column(Boolean, nullable=True)


class MonitoringElektromeryBinaryConfigTimeRepairAudit(Base):
    __tablename__ = 'elektromery_binary_config_time_repair_audit'
    __table_args__ = {'schema': 'monitoring'}
    audit_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"monitoring".elektromery_binary_config_time_repair_audit_audit_id_seq\'::regclass)'))
    repair_batch: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    source_key: Mapped[str] = mapped_column(String(100), nullable=False)
    source_name: Mapped[str] = mapped_column(String(20), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    old_timestamp_offset_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    new_timestamp_offset_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))


class MonitoringElektromeryBinaryTimeRepairAudit(Base):
    __tablename__ = 'elektromery_binary_time_repair_audit'
    __table_args__ = {'schema': 'monitoring'}
    audit_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"monitoring".elektromery_binary_time_repair_audit_audit_id_seq\'::regclass)'))
    repair_batch: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    table_name: Mapped[str] = mapped_column(String(40), nullable=False)
    row_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    source_key: Mapped[str] = mapped_column(String(100), nullable=False)
    source_name: Mapped[str] = mapped_column(String(20), nullable=False)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    sample_index: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    old_date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    new_date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    delta: Mapped[float | None] = mapped_column(DOUBLE_PRECISION, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))


class MonitoringManometryImportState(Base):
    __tablename__ = 'manometry_import_state'
    __table_args__ = {'schema': 'monitoring'}
    zdroj: Mapped[str] = mapped_column(String(20), primary_key=True, nullable=False)
    last_source_recid: Mapped[int] = mapped_column(BigInteger, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))


class MonitoringTimeSemanticsMissingBackfillAudit(Base):
    __tablename__ = 'time_semantics_missing_backfill_audit'
    __table_args__ = {'schema': 'monitoring'}
    repair_batch: Mapped[datetime] = mapped_column(DateTime(timezone=False), primary_key=True, nullable=False)
    measurement_table: Mapped[str] = mapped_column(String(80), primary_key=True, nullable=False)
    row_id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    identifikace: Mapped[str | None] = mapped_column(String(250), nullable=True)
    zdroj: Mapped[str | None] = mapped_column(String(20), nullable=True)
    date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    old_source_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    old_time_utc: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    old_time_basis: Mapped[str | None] = mapped_column(String(40), nullable=True)
    old_source_timezone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    old_source_utc_offset_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    old_time_fold: Mapped[int | None] = mapped_column(Integer, nullable=True)
    old_timestamp_position: Mapped[str | None] = mapped_column(String(20), nullable=True)
    new_source_date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    new_time_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    new_time_basis: Mapped[str] = mapped_column(String(40), nullable=False)
    new_source_timezone: Mapped[str] = mapped_column(String(64), nullable=False)
    new_source_utc_offset_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    new_time_fold: Mapped[int | None] = mapped_column(Integer, nullable=True)
    new_timestamp_position: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False, server_default=text('now()'))


class MonitoringHistorieVetviScvk(Base):
    __tablename__ = 'historie_vetvi_scvk'
    __table_args__ = {'schema': 'monitoring'}
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, server_default=text('nextval(\'"monitoring".historie_vetvi_scvk_id_seq\'::regclass)'))
    branch_key: Mapped[str] = mapped_column(String(20), nullable=False)
    branch_title: Mapped[str] = mapped_column(String(100), nullable=False)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    valid_to_exclusive: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    source_valid_to_inclusive: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    source: Mapped[str] = mapped_column(String(80), nullable=False)
    source_table: Mapped[str | None] = mapped_column(String(120), nullable=True)
    source_row_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    source_node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    source_interval_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_fingerprint: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text('now()'))
    created_by: Mapped[str] = mapped_column(Text, nullable=False, server_default=text('CURRENT_USER'))
    note: Mapped[str | None] = mapped_column(Text, nullable=True)


from datetime import datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, Text, Float, Boolean, BigInteger, Integer, Numeric, DateTime, func, Index, \
    UniqueConstraint, text, CheckConstraint
from geoalchemy2 import Geometry
from typing import List



class Base(DeclarativeBase):
    pass


class VodomeryIdentifikace(Base):
    __tablename__ = 'vodomery_identifikace'
    __table_args__ = {'schema': 'evidence'}
    identifikace: Mapped[str] = mapped_column(String(250), primary_key=True)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_present: Mapped[bool] = mapped_column(Boolean, nullable=False)



# SČVK vodoměry dbo na PG
class Vodomer_SCVK_Zarizeni(Base):
    __tablename__ = 'Zarizeni_vodomery_SCVK'
    __table_args__ = {'schema': 'dbo'}

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    odberne_misto: Mapped[str] = mapped_column(nullable=False)
    seriove_cislo: Mapped[str] = mapped_column(nullable=False, unique=True)
    MBUS: Mapped[str] = mapped_column(String(20), nullable=False)
    mm_id: Mapped[str] = mapped_column(String(20), nullable=True)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=True)
    instalovano: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)

    # Relationships
    alarmy: Mapped[List["Vodomer_SCVK_Alarm"]] = relationship("Vodomer_SCVK_Alarm", back_populates="zarizeni")
    mereni: Mapped[List["Vodomer_SCVK_Mereni"]] = relationship("Vodomer_SCVK_Mereni", back_populates="zarizeni")


    def __repr__(self) -> str:
        return f"{self.identifikace} - {self.seriove_cislo} - {self.identifikace} - {self.instalovano}"



# SČVK alarm pro vodoměry dbo na PG
class Vodomer_SCVK_Alarm(Base):
    __tablename__ = 'Alarmy_vodomery_SCVK'
    __table_args__ = {'schema': 'dbo'}

    recid: Mapped[str] = mapped_column(String(36), primary_key=True) # UUID
    odberne_misto: Mapped[str] = mapped_column(nullable=False)
    seriove_cislo : Mapped[str] = mapped_column(ForeignKey('dbo.Zarizeni_vodomery_SCVK.seriove_cislo'), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False)
    alarm_start: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=True)
    alarm_stop: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=True)
    type: Mapped[str] = mapped_column(String(50), nullable=True)

    # Relationship
    zarizeni: Mapped["Vodomer_SCVK_Zarizeni"] = relationship("Vodomer_SCVK_Zarizeni", back_populates="alarmy")


    def __repr__(self) -> str:
        return f"{self.odberne_misto} - {self.seriove_cislo} - {self.alarm_start} - {self.type}"



# SČVK měření vodoměry dbo na PG
class Vodomer_SCVK_Mereni(Base):
    __tablename__ = 'Mereni_vodomery_SCVK'
    __table_args__ = {'schema': 'dbo'}

    recid: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    odberne_misto: Mapped[str] = mapped_column(nullable=False)
    seriove_cislo: Mapped[str] = mapped_column(ForeignKey('dbo.Zarizeni_vodomery_SCVK.seriove_cislo'), nullable=False)
    objem: Mapped[float] = mapped_column(Float, nullable=False)
    platne: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    temp: Mapped[float] = mapped_column(Float, nullable=True)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=True)

    # Relationship
    zarizeni: Mapped["Vodomer_SCVK_Zarizeni"] = relationship("Vodomer_SCVK_Zarizeni", back_populates="mereni")


    def __repr__(self) -> str:
        return f"{self.odberne_misto} - {self.seriove_cislo} - {self.objem}"





# areálové + SČVK vodoměry zařízení monitoring na MS
class Vodomer_areal_Zarizeni(Base):
    __tablename__ = 'Zarizeni_vodomery'
    __table_args__ = {'schema': 'dbo'}


    identifikace: Mapped[str] = mapped_column(String(250), primary_key=True, nullable=False, unique=True)
    seriove_cislo: Mapped[str] = mapped_column(String(250), unique=True, nullable=True)
    MBUS: Mapped[str] = mapped_column(String(250), nullable=False)
    pozice: Mapped[str] = mapped_column(String(250), nullable=True)
    podruzny: Mapped[str] = mapped_column(String(250), nullable=True)
    mistnost: Mapped[str] = mapped_column(String(250), nullable=True)
    objekt: Mapped[str] = mapped_column(String(50), nullable=True)
    patro: Mapped[str] = mapped_column(String(10), nullable=True)
    umisteni: Mapped[str] = mapped_column(String(250), nullable=True)
    napaji: Mapped[str] = mapped_column(String(250), nullable=True)
    koncovy_odberatel: Mapped[str] = mapped_column(String(250), nullable=True)
    platnost_cejchu: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=True)
    redukcni_ventil: Mapped[str] = mapped_column(String(250), nullable=True)
    filtr: Mapped[str] = mapped_column(String(250), nullable=True)
    poznamka_vodomery: Mapped[str] = mapped_column(String(250), nullable=True)
    foto: Mapped[str] = mapped_column(String(550), nullable=True)
    node_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)


    # Relationships

    mereni: Mapped[List["Vodomer_areal_Mereni"]] = relationship("Vodomer_areal_Mereni", back_populates="zarizeni")
    mereni_vse: Mapped[List["Mereni_vodomery"]] = relationship("Mereni_vodomery", primaryjoin="Vodomer_areal_Zarizeni.identifikace==foreign(Mereni_vodomery.identifikace)", viewonly=True,)
    # mereni_SCVK: Mapped[List["Vodomer_SCVK_Mereni_MS"]] = relationship("Vodomer_SCVK_Mereni_MS", back_populates="zarizeni")

    def __repr__(self) -> str:
        return f"{self.identifikace} - {self.seriove_cislo} - {self.MBUS} - {self.platnost_cejchu}"




#   areálové vodoměry měření monitoring na MS
class Vodomer_areal_Mereni(Base):
    __tablename__ = 'Mereni_vodomery'
    __table_args__ = {'schema': 'dbo'}


    recid: Mapped[int] = mapped_column(primary_key=True)
    identifikace: Mapped[str] = mapped_column(String(250), ForeignKey('dbo.Zarizeni_vodomery.identifikace'), nullable=False)
    seriove_cislo: Mapped[str] = mapped_column(String(250), nullable=False)
    objem: Mapped[float] = mapped_column(Float, nullable=False)
    platne: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)


    # Relationship
    zarizeni: Mapped["Vodomer_areal_Zarizeni"] = relationship("Vodomer_areal_Zarizeni", back_populates="mereni")

    def __repr__(self) -> str:
        return f"{self.identifikace} - {self.seriove_cislo} - {self.objem}"





# areálové + SČVK vodoměry evidence na PG
class Vodomer_areal_Zarizeni_QGIS(Base):
    __tablename__ = 'vodoměry'
    __table_args__ = {'schema': 'evidence'}


    identifikace: Mapped[str] = mapped_column(String(250), primary_key=True, nullable=False, unique=True)
    geom: Mapped[Geometry] = mapped_column(Geometry(geometry_type='POINT', srid=5514, spatial_index=True), nullable=True)
    seriove_cislo: Mapped[str] = mapped_column(String(250), nullable=True)
    MBUS: Mapped[str] = mapped_column(String(250), nullable=False)
    pozice: Mapped[str] = mapped_column(String(250), nullable=True)
    podruzny: Mapped[str] = mapped_column(String(250), nullable=True)
    mistnost: Mapped[str] = mapped_column(String(250), nullable=True)
    objekt: Mapped[str] = mapped_column(String(50), nullable=True)
    patro: Mapped[str] = mapped_column(String(10), nullable=True)
    umisteni: Mapped[str] = mapped_column(String(250), nullable=True)
    napaji: Mapped[str] = mapped_column(String(250), nullable=True)
    koncovy_odberatel: Mapped[str] = mapped_column(String(250), nullable=True)
    platnost_cejchu: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=True)
    redukcni_ventil: Mapped[str] = mapped_column(String(250), nullable=True)
    filtr: Mapped[str] = mapped_column(String(250), nullable=True)
    poznamka_vodomery: Mapped[str] = mapped_column(String(250), nullable=True)
    vetev: Mapped[str] = mapped_column(String(30), nullable=True)
    foto: Mapped[str] = mapped_column(String(550), nullable=True)

    # Relationships
    mereni: Mapped[List["Mereni_vodomery"]] = relationship(
        "Mereni_vodomery", viewonly=True,
        primaryjoin="Vodomer_areal_Zarizeni_QGIS.identifikace==foreign(Mereni_vodomery.identifikace)")

    def __repr__(self) -> str:
        return f"{self.identifikace} - {self.seriove_cislo} - {self.MBUS} - {self.platnost_cejchu}"






# areálové + SČVK vodoměry měření monitoring na PG, připraveno na alerting
class Mereni_vodomery(Base):
    __tablename__ = "Mereni_vodomery_vse"
    __table_args__ = (UniqueConstraint("identifikace", "date", "zdroj", name="uq_ident_date_zdroj"),
                        UniqueConstraint("source_recid", "zdroj", name="uq_source_recid_zdroj"),
                        Index("ix_ident_interval_slot","identifikace", "interval_minutes", "day_of_week", "slot"),
                        Index("ix_ident_date_desc", "identifikace", "date"),
                        Index("ix_date_desc", "date"),
        {"schema": "monitoring"},
    )

    # vlastní PK v PG
    id: Mapped[int] = mapped_column(primary_key=True)

    # původní recid z MS (pro inkrementální sync)
    source_recid: Mapped[int] = mapped_column(BigInteger, index=True, nullable=True)

    identifikace: Mapped[str] = mapped_column(String(250), ForeignKey('evidence.vodomery_identifikace.identifikace', ondelete="RESTRICT", onupdate="RESTRICT", name="fk_vodomery_mereni_ident_reference"), nullable=False)
    seriove_cislo: Mapped[str] = mapped_column(String(250), nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    source_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    time_utc: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    time_basis: Mapped[str | None] = mapped_column(String(40), nullable=True)
    source_timezone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source_utc_offset_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    time_fold: Mapped[int | None] = mapped_column(Integer, nullable=True)
    timestamp_position: Mapped[str | None] = mapped_column(String(20), nullable=True)
    objem: Mapped[float] = mapped_column(Float, nullable=False)
    delta: Mapped[float] = mapped_column(Float, nullable=True)
    interval_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    day_of_week: Mapped[int] = mapped_column(Integer, nullable=False)
    slot: Mapped[int] = mapped_column(Integer, nullable=False)
    nocni_odber: Mapped[bool] = mapped_column(Boolean, default=False)
    platne: Mapped[bool] = mapped_column(Boolean, default=True)
    gap_detected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  # --- Nové produkční flagy ---
    synthetic: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  # --- Nové produkční flagy ---
    zdroj: Mapped[str] = mapped_column(String(20), nullable=False)  # AREAL / SCVK
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=func.now(), nullable=False) # audit
    reset_detected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationship
    zarizeni: Mapped["Vodomer_areal_Zarizeni_QGIS"] = relationship(
        "Vodomer_areal_Zarizeni_QGIS", viewonly=True,
        primaryjoin="foreign(Mereni_vodomery.identifikace)==Vodomer_areal_Zarizeni_QGIS.identifikace")
    odberne_misto: Mapped["VodomeryIdentifikace"] = relationship("VodomeryIdentifikace", viewonly=True)


    def __repr__(self) -> str:
        return f"{self.identifikace} - {self.seriove_cislo} - {self.objem}"






# areálové + SČVK vodoměry anomaly
class VodomeryProfilesAnomaly(Base):
    __tablename__ = "vodomery_anomaly_profiles"
    __table_args__ = (UniqueConstraint("identifikace", "interval_minutes", "day_of_week", "slot", "model_version", name="uq_profile_key"),
                        Index("ix_profile_lookup", "identifikace", "interval_minutes", "day_of_week", "slot"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    identifikace: Mapped[str] = mapped_column(String(250), ForeignKey('evidence.vodomery_identifikace.identifikace', ondelete="RESTRICT", onupdate="RESTRICT", name="fk_vodomery_profiles_ident_reference"), nullable=False)
    interval_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    day_of_week: Mapped[int] = mapped_column(Integer, nullable=False)
    slot: Mapped[int] = mapped_column(Integer, nullable=False)
    median: Mapped[float] = mapped_column(Float, nullable=False)
    mean: Mapped[float] = mapped_column(Float, nullable=False)
    p10: Mapped[float] = mapped_column(Float, nullable=False)
    p90: Mapped[float] = mapped_column(Float, nullable=False)
    std: Mapped[float] = mapped_column(Float, nullable=False)
    model_version: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)
    sample_size: Mapped[int] = mapped_column(Integer, nullable=False)


class VodomeryModelValidationRun(Base):
    __tablename__ = "vodomery_model_validation_runs"
    __table_args__ = (
        Index("ix_model_validation_runs_model_created", "model_version", "created_at"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    model_version: Mapped[int] = mapped_column(Integer, nullable=False)
    train_start: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    train_end: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    validation_start: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    validation_end: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    deploy_start: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    deploy_end: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    selected_device_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    inserted_profile_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)


class VodomeryModelValidationMetric(Base):
    __tablename__ = "vodomery_model_validation_metrics"
    __table_args__ = (
        UniqueConstraint("run_id", "identifikace", "strategy_key", name="uq_validation_metric_run_ident_strategy"),
        Index("ix_validation_metric_run", "run_id"),
        Index("ix_validation_metric_model_selected", "model_version", "selected"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[int] = mapped_column(
        ForeignKey("monitoring.vodomery_model_validation_runs.id", ondelete="CASCADE"),
        nullable=False,
    )
    model_version: Mapped[int] = mapped_column(Integer, nullable=False)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    strategy_key: Mapped[str] = mapped_column(String(50), nullable=False)
    validation_total_count: Mapped[int] = mapped_column(Integer, nullable=False)
    matched_validation_count: Mapped[int] = mapped_column(Integer, nullable=False)
    coverage: Mapped[float] = mapped_column(Float, nullable=False)
    mae: Mapped[float] = mapped_column(Float, nullable=False)
    rmse: Mapped[float] = mapped_column(Float, nullable=False)
    bias: Mapped[float] = mapped_column(Float, nullable=False)
    selected: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)


class VodomeryModelSelectionRun(Base):
    __tablename__ = "vodomery_model_selection_runs"
    __table_args__ = (
        Index("ix_model_selection_runs_created", "created_at"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    train_start: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    train_end: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    validation_start: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    validation_end: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    deploy_start: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    deploy_end: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    selected_model_version: Mapped[int] = mapped_column(Integer, nullable=False)
    selected_model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)


class VodomeryModelSelectionCandidate(Base):
    __tablename__ = "vodomery_model_selection_candidates"
    __table_args__ = (
        UniqueConstraint("selection_run_id", "model_version", name="uq_model_selection_candidate_run_version"),
        Index("ix_model_selection_candidates_run", "selection_run_id"),
        Index("ix_model_selection_candidates_selected", "selected"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    selection_run_id: Mapped[int] = mapped_column(
        ForeignKey("monitoring.vodomery_model_selection_runs.id", ondelete="CASCADE"),
        nullable=False,
    )
    model_version: Mapped[int] = mapped_column(Integer, nullable=False)
    model_key: Mapped[str | None] = mapped_column(String(80), nullable=True)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    training_window_months: Mapped[int | None] = mapped_column(Integer, nullable=True)
    validation_window_months: Mapped[int | None] = mapped_column(Integer, nullable=True)
    selection_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    validation_total_count: Mapped[int] = mapped_column(Integer, nullable=False)
    matched_validation_count: Mapped[int] = mapped_column(Integer, nullable=False)
    coverage: Mapped[float] = mapped_column(Float, nullable=False)
    mae: Mapped[float | None] = mapped_column(Float, nullable=True)
    rmse: Mapped[float | None] = mapped_column(Float, nullable=True)
    bias: Mapped[float | None] = mapped_column(Float, nullable=True)
    rolling_backtest_fold_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    rolling_validation_total_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rolling_matched_validation_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rolling_coverage: Mapped[float | None] = mapped_column(Float, nullable=True)
    rolling_mae: Mapped[float | None] = mapped_column(Float, nullable=True)
    rolling_rmse: Mapped[float | None] = mapped_column(Float, nullable=True)
    rolling_bias: Mapped[float | None] = mapped_column(Float, nullable=True)
    rolling_wape: Mapped[float | None] = mapped_column(Float, nullable=True)
    profile_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    selected: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)



class VodomeryModelSelectionDeviceCandidate(Base):
    __tablename__ = "vodomery_model_selection_device_candidates"
    __table_args__ = (
        UniqueConstraint(
            "selection_run_id",
            "model_version",
            "identifikace",
            name="uq_model_selection_device_candidate_run_model_ident",
        ),
        Index("ix_model_selection_device_candidates_run", "selection_run_id"),
        Index("ix_model_selection_device_candidates_ident", "identifikace"),
        Index("ix_model_selection_device_candidates_best", "selection_run_id", "best_for_identifier"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    selection_run_id: Mapped[int] = mapped_column(
        ForeignKey("monitoring.vodomery_model_selection_runs.id", ondelete="CASCADE"),
        nullable=False,
    )
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    model_version: Mapped[int] = mapped_column(Integer, nullable=False)
    model_key: Mapped[str | None] = mapped_column(String(80), nullable=True)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    selection_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    rolling_backtest_fold_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    rolling_validation_total_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    rolling_matched_validation_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    rolling_coverage: Mapped[float] = mapped_column(Float, nullable=False, server_default=text("0"))
    rolling_mae: Mapped[float | None] = mapped_column(Float, nullable=True)
    rolling_rmse: Mapped[float | None] = mapped_column(Float, nullable=True)
    rolling_bias: Mapped[float | None] = mapped_column(Float, nullable=True)
    rolling_wape: Mapped[float | None] = mapped_column(Float, nullable=True)
    best_for_identifier: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)


# areálové + SČVK vodoměry se stavem expected zero
class VodomeryExpectedZero(Base):
    __tablename__ = "vodomery_expected_zero"
    __table_args__ = {"schema": "monitoring"}

    identifikace: Mapped[str] = mapped_column(
        String(250),
        ForeignKey("evidence.vodomery_identifikace.identifikace", ondelete="RESTRICT", onupdate="RESTRICT", name="fk_vodomery_expected_zero_ident_reference"),
        primary_key=True,
    )
    updated_by: Mapped[str | None] = mapped_column(String(150), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        server_default=text("now()"),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        server_default=text("now()"),
        onupdate=text("now()"),
        nullable=False,
    )


class VodomeryOutlierReview(Base):
    __tablename__ = "vodomery_outlier_reviews"
    __table_args__ = (
        CheckConstraint(
            "detection_kind IN ('NORMAL_DELTA','GAP_MEAN')",
            name="ck_outlier_review_detection_kind_valid",
        ),
        CheckConstraint(
            "review_status IN ('PENDING','CONFIRMED_OUTLIER','CONFIRMED_CONSUMPTION')",
            name="ck_outlier_review_status_valid",
        ),
        UniqueConstraint("identifikace", "date", "zdroj", name="uq_outlier_review_ident_date_source"),
        Index("ix_outlier_review_status_date", "review_status", "date"),
        Index("ix_outlier_review_ident_date", "identifikace", "date"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    zdroj: Mapped[str] = mapped_column(String(20), nullable=False)
    source_recid: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    seriove_cislo: Mapped[str] = mapped_column(String(250), nullable=False)
    interval_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    detection_kind: Mapped[str] = mapped_column(String(20), nullable=False)
    current_objem: Mapped[float] = mapped_column(Float, nullable=False)
    baseline_objem: Mapped[float | None] = mapped_column(Float, nullable=True)
    baseline_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    next_baseline_objem: Mapped[float | None] = mapped_column(Float, nullable=True)
    next_baseline_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    candidate_delta: Mapped[float] = mapped_column(Float, nullable=False)
    threshold_delta: Mapped[float | None] = mapped_column(Float, nullable=True)
    sample_size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    median_delta: Mapped[float | None] = mapped_column(Float, nullable=True)
    p90_delta: Mapped[float | None] = mapped_column(Float, nullable=True)
    p99_delta: Mapped[float | None] = mapped_column(Float, nullable=True)
    std_delta: Mapped[float | None] = mapped_column(Float, nullable=True)
    review_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'PENDING'"),
    )
    review_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        server_default=text("now()"),
        nullable=False,
    )


class VodomeryOutlierEmailDelivery(Base):
    __tablename__ = "vodomery_outlier_email_deliveries"
    __table_args__ = (
        CheckConstraint(
            "status IN ('PENDING','SENT','FAILED','SKIPPED')",
            name="ck_outlier_email_delivery_status_valid",
        ),
        UniqueConstraint(
            "review_id",
            "rule_id",
            "recipient_email",
            name="uq_outlier_email_delivery_review_rule_recipient",
        ),
        Index("ix_outlier_email_delivery_status", "status"),
        Index("ix_outlier_email_delivery_recipient_created", "recipient_email", "created_at"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    review_id: Mapped[int] = mapped_column(
        ForeignKey("monitoring.vodomery_outlier_reviews.id", ondelete="CASCADE"),
        nullable=False,
    )
    rule_id: Mapped[int | None] = mapped_column(
        ForeignKey("monitoring.vodomery_alert_rules.id", ondelete="SET NULL"),
        nullable=True,
    )
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    review_date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    zdroj: Mapped[str] = mapped_column(String(20), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    detection_kind: Mapped[str] = mapped_column(String(20), nullable=False)
    recipient_email: Mapped[str] = mapped_column(String(250), nullable=False)
    summary_group_key: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default=text("'PENDING'"))
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)




# areálové + SČVK vodoměry anomaly score
class VodomeryAnomalyScore(Base):
    __tablename__ = "vodomery_anomaly_scores"
    __table_args__ = (
        UniqueConstraint("measurement_id", "model_version", name="uq_score_measurement_model"),
        Index("ix_score_ident_date", "identifikace", "date"),
        Index("ix_score_is_anomaly", "is_anomaly"),
        Index("ix_score_processed", "processed"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    measurement_id: Mapped[int] = mapped_column(ForeignKey("monitoring.Mereni_vodomery_vse.id", ondelete="CASCADE"), nullable=False)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    actual_value: Mapped[float] = mapped_column(Float, nullable=False)
    expected_mean: Mapped[float] = mapped_column(Float, nullable=False)
    expected_std: Mapped[float] = mapped_column(Float, nullable=False)
    expected_median: Mapped[float] = mapped_column(Float, nullable=False)
    expected_p10: Mapped[float] = mapped_column(Float, nullable=False)
    expected_p90: Mapped[float] = mapped_column(Float, nullable=False)
    deviation: Mapped[float] = mapped_column(Float, nullable=False)
    z_score: Mapped[float] = mapped_column(Float, nullable=False)
    is_anomaly: Mapped[bool] = mapped_column(Boolean, nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=True)
    model_version: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)
    processed: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))





# pomocná tabulka pro VodomeryAnomalyScore
class VodomeryScoringState(Base):
    __tablename__ = "vodomery_scoring_state"
    __table_args__ = {"schema": "monitoring"}

    model_version: Mapped[int] = mapped_column(Integer, primary_key=True)
    last_measurement_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), onupdate=text("now()"), nullable=False)




# areálové + SČVK vodoměry event
class VodomeryAnomalyEvent(Base):
    __tablename__ = "vodomery_anomaly_events"
    __table_args__ = (
        CheckConstraint("event_type IN ('NIGHT_USAGE','SPIKE','LONG_LEAK','SUSTAINED_HIGH_USAGE','ZERO_FLOW','EXPECTED_ZERO_USAGE')", name="ck_event_type_valid"), # povolené typy eventů
        Index("uq_event_active_true","identifikace", "event_type", "model_version", unique=True, postgresql_where=text("is_active = true")), # 🔥 klíčový partial unique index, dovolí jen 1 aktivní event pro danou kombinaci
        Index("ix_event_lookup","identifikace", "event_type", "model_version"), # běžný index pro rychlé filtrování historie

        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    identifikace: Mapped[str] = mapped_column(String(250), ForeignKey("evidence.vodomery_identifikace.identifikace", ondelete="RESTRICT", onupdate="RESTRICT", name="fk_vodomery_events_ident_reference"), nullable=False)
    event_type: Mapped[str] = mapped_column(String(30), nullable=False)
    model_version: Mapped[int] = mapped_column(Integer, nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=True)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    max_z_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    avg_z_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    total_deviation: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    resolved: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    resolved_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=True)
    last_score_time: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)





# konfigurace alertingu pro vodoměry
class VodomeryAlertRule(Base):
    __tablename__ = "vodomery_alert_rules"
    __table_args__ = (
        CheckConstraint(
            "event_type IS NULL OR event_type IN ('NIGHT_USAGE','SPIKE','LONG_LEAK','SUSTAINED_HIGH_USAGE','ZERO_FLOW','EXPECTED_ZERO_USAGE','OUTLIER_REVIEW')",
            name="ck_alert_rule_event_type_valid",
        ),
        CheckConstraint(
            "severity_min IN ('LOW','MEDIUM','HIGH','CRITICAL')",
            name="ck_alert_rule_severity_min_valid",
        ),
        CheckConstraint(
            "send_on IN ('ACTIVE','RESOLVED','BOTH')",
            name="ck_alert_rule_send_on_valid",
        ),
        CheckConstraint(
            "min_duration_minutes >= 0",
            name="ck_alert_rule_min_duration_non_negative",
        ),
        Index("ix_alert_rule_enabled", "enabled"),
        Index("ix_alert_rule_ident_event", "identifikace", "event_type", "enabled"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    rule_name: Mapped[str] = mapped_column(String(150), nullable=False)
    identifikace: Mapped[str | None] = mapped_column(
        String(250),
        ForeignKey("evidence.vodomery_identifikace.identifikace", ondelete="RESTRICT", onupdate="RESTRICT", name="fk_vodomery_alert_rules_ident_reference"),
        nullable=True,
    )
    event_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
    severity_min: Mapped[str] = mapped_column(String(20), nullable=False, server_default=text("'HIGH'"))
    min_duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("120"))
    send_on: Mapped[str] = mapped_column(String(10), nullable=False, server_default=text("'ACTIVE'"))
    recipient_email: Mapped[str] = mapped_column(String(250), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    updated_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        server_default=text("now()"),
        onupdate=text("now()"),
        nullable=False,
    )




# audit odeslání alertů; více alertů může být seskupeno do jednoho souhrnného emailu
class VodomeryAlertDelivery(Base):
    __tablename__ = "vodomery_alert_deliveries"
    __table_args__ = (
        CheckConstraint(
            "alert_state IN ('ACTIVE_THRESHOLD','RESOLVED')",
            name="ck_alert_delivery_state_valid",
        ),
        CheckConstraint(
            "status IN ('PENDING','SENT','FAILED','SKIPPED')",
            name="ck_alert_delivery_status_valid",
        ),
        UniqueConstraint(
            "event_id",
            "rule_id",
            "alert_state",
            "recipient_email",
            name="uq_alert_delivery_event_rule_state_recipient",
        ),
        Index("ix_alert_delivery_status", "status"),
        Index("ix_alert_delivery_recipient_created", "recipient_email", "created_at"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(
        ForeignKey("monitoring.vodomery_anomaly_events.id", ondelete="CASCADE"),
        nullable=False,
    )
    rule_id: Mapped[int | None] = mapped_column(
        ForeignKey("monitoring.vodomery_alert_rules.id", ondelete="SET NULL"),
        nullable=True,
    )
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    event_type: Mapped[str] = mapped_column(String(30), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    recipient_email: Mapped[str] = mapped_column(String(250), nullable=False)
    alert_state: Mapped[str] = mapped_column(String(20), nullable=False)
    summary_group_key: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default=text("'PENDING'"))
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)





# pomocná tabulka pro VodomeryAnomalyEvent
class VodomeryEventState(Base):
    __tablename__ = "vodomery_event_state"
    __table_args__ = (
        UniqueConstraint("identifikace", "event_type", "model_version", name="uq_event_state_unique"),
        Index("ix_event_state_lookup","identifikace", "event_type", "model_version"),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
    event_type: Mapped[str] = mapped_column(String(30), nullable=False)
    model_version: Mapped[int] = mapped_column(Integer, nullable=False)
    consecutive_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    accumulator: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    is_event_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    event_start_time: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    last_score_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)




# pomocná tabulka pro VodomeryAnomalyEvent
class VodomeryEventEngineState(Base):
    __tablename__ = "vodomery_event_engine_state"
    __table_args__ = {"schema": "monitoring"}

    id: Mapped[int] = mapped_column(primary_key=True)
    model_version: Mapped[int] = mapped_column(Integer, unique=True, nullable=False)
    last_score_id: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=text("now()"), nullable=False)





# pomocná tabulka pro Aleting
class VodomeryAlertSubscription(Base):
    __tablename__ = "vodomery_alert_subscriptions"
    __table_args__ = (
        CheckConstraint(
            "channel IN ('EMAIL','SMS')",
            name="ck_vodomery_alert_subscriptions_channel",
        ),
        CheckConstraint(
            "alert_type IN ('CREATED','RESOLVED','BOTH')",
            name="ck_vodomery_alert_subscriptions_alert_type",
        ),
        CheckConstraint(
            "severity_min IN ('LOW','MEDIUM','HIGH','CRITICAL')",
            name="ck_vodomery_alert_subscriptions_severity_min",
        ),
        CheckConstraint(
            "event_type IS NULL OR event_type IN "
            "('NIGHT_USAGE','SPIKE','LONG_LEAK','SUSTAINED_HIGH_USAGE','ZERO_FLOW','EXPECTED_ZERO_USAGE','OUTLIER_REVIEW')",
            name="ck_vodomery_alert_subscriptions_event_type",
        ),
        Index(
            "ix_vodomery_alert_subscriptions_enabled",
            "enabled",
        ),
        Index(
            "ix_vodomery_alert_subscriptions_lookup",
            "identifikace",
            "event_type",
            "severity_min",
            "enabled",
        ),
        {"schema": "monitoring"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    identifikace: Mapped[str | None] = mapped_column(
        String(250),
        ForeignKey("evidence.vodomery_identifikace.identifikace", ondelete="RESTRICT", onupdate="RESTRICT", name="fk_vodomery_subscriptions_ident_reference"),
        nullable=True,
    )
    event_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
    severity_min: Mapped[str] = mapped_column(String(20), nullable=False, default="HIGH")
    channel: Mapped[str] = mapped_column(String(10), nullable=False)
    recipient: Mapped[str] = mapped_column(String(250), nullable=False)
    recipient_label: Mapped[str | None] = mapped_column(String(150), nullable=True)
    alert_type: Mapped[str] = mapped_column(String(10), nullable=False, default="BOTH")
    enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true"),
    )
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        server_default=text("now()"),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        server_default=text("now()"),
        onupdate=text("now()"),
        nullable=False,
    )


#
# # pomocná tabulka pro Aleting
# class VodomeryAlertDelivery(Base):
#     __tablename__ = "vodomery_alert_deliveries"
#     __table_args__ = (
#         CheckConstraint(
#             "channel IN ('EMAIL','SMS')",
#             name="ck_vodomery_alert_deliveries_channel",
#         ),
#         CheckConstraint(
#             "alert_type IN ('CREATED','RESOLVED')",
#             name="ck_vodomery_alert_deliveries_alert_type",
#         ),
#         CheckConstraint(
#             "status IN ('PENDING','SENT','FAILED','SKIPPED')",
#             name="ck_vodomery_alert_deliveries_status",
#         ),
#         UniqueConstraint(
#             "event_id",
#             "alert_type",
#             "channel",
#             "recipient",
#             name="uq_vodomery_alert_deliveries_once",
#         ),
#         Index(
#             "ix_vodomery_alert_deliveries_event",
#             "event_id",
#         ),
#         Index(
#             "ix_vodomery_alert_deliveries_status",
#             "status",
#         ),
#         Index(
#             "ix_vodomery_alert_deliveries_ident",
#             "identifikace",
#             "created_at",
#         ),
#         {"schema": "monitoring"},
#     )
#
#     id: Mapped[int] = mapped_column(primary_key=True)
#     event_id: Mapped[int] = mapped_column(
#         ForeignKey("monitoring.vodomery_anomaly_events.id", ondelete="CASCADE"),
#         nullable=False,
#     )
#     subscription_id: Mapped[int | None] = mapped_column(
#         ForeignKey("monitoring.vodomery_alert_subscriptions.id", ondelete="SET NULL"),
#         nullable=True,
#     )
#
#     # denormalizace kvůli auditu a snadnému reportingu
#     identifikace: Mapped[str] = mapped_column(String(250), nullable=False)
#     event_type: Mapped[str] = mapped_column(String(30), nullable=False)
#     severity: Mapped[str] = mapped_column(String(20), nullable=False)
#
#     alert_type: Mapped[str] = mapped_column(String(10), nullable=False)
#     channel: Mapped[str] = mapped_column(String(10), nullable=False)
#     recipient: Mapped[str] = mapped_column(String(250), nullable=False)
#
#     status: Mapped[str] = mapped_column(
#         String(20),
#         nullable=False,
#         server_default=text("'PENDING'"),
#     )
#     subject: Mapped[str | None] = mapped_column(String(250), nullable=True)
#     body: Mapped[str | None] = mapped_column(Text, nullable=True)
#     error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
#
#     attempt_count: Mapped[int] = mapped_column(
#         Integer,
#         nullable=False,
#         server_default=text("0"),
#     )
#     last_attempt_at: Mapped[datetime | None] = mapped_column(
#         DateTime(timezone=False),
#         nullable=True,
#     )
#     sent_at: Mapped[datetime | None] = mapped_column(
#         DateTime(timezone=False),
#         nullable=True,
#     )
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime(timezone=False),
#         server_default=text("now()"),
#         nullable=False,
#     )

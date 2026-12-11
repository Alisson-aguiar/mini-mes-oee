from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from mini_mes.infrastructure.database.session import Base


class MachineStatus(StrEnum):
    RUNNING = "RUNNING"
    IDLE = "IDLE"
    MAINTENANCE = "MAINTENANCE"
    OFFLINE = "OFFLINE"


class OrderStatus(StrEnum):
    PLANNED = "PLANNED"
    RELEASED = "RELEASED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class InspectionResult(StrEnum):
    OK = "OK"
    DEFECT = "DEFECT"


class Machine(Base):
    __tablename__ = "machines"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    status: Mapped[MachineStatus] = mapped_column(default=MachineStatus.OFFLINE)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relacionamento 1:N (Uma máquina tem várias ordens)
    orders: Mapped[list["ProductionOrder"]] = relationship(back_populates="machine")


class ProductionOrder(Base):
    __tablename__ = "production_orders"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # ID vindo do ERP (SAP/TOTVS) para rastreabilidade
    erp_order_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)

    product_code: Mapped[str] = mapped_column(String(50), index=True)
    target_quantity: Mapped[float] = mapped_column(Numeric(10, 2))
    status: Mapped[OrderStatus] = mapped_column(default=OrderStatus.PLANNED)

    # Chave estrangeira para a máquina
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"))

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now(), server_default=func.now()
    )

    # Relacionamento N:1 (Uma ordem pertence a uma máquina)
    machine: Mapped["Machine"] = relationship(back_populates="orders")


class OeeSnapshot(Base):
    __tablename__ = "oee_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"))

    # Os 3 pilares do OEE e o resultado final (valores de 0.0 a 1.0)
    availability: Mapped[float] = mapped_column(Numeric(5, 4))
    performance: Mapped[float] = mapped_column(Numeric(5, 4))
    quality: Mapped[float] = mapped_column(Numeric(5, 4))
    oee: Mapped[float] = mapped_column(Numeric(5, 4))

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class QualityInspection(Base):
    __tablename__ = "quality_inspections"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id"))

    result: Mapped[InspectionResult] = mapped_column()
    # Nível de confiança da IA (0.0 a 1.0)
    confidence: Mapped[float] = mapped_column(Numeric(5, 4))
    # Área do defeito detectado (em pixels, útil para análise)
    defect_area: Mapped[float] = mapped_column(default=0.0)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

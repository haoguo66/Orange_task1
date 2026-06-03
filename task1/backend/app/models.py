from sqlalchemy import Column, Integer, String, DateTime, Enum as SAEnum, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from .database import Base


class UserRole(str, enum.Enum):
    admin = "admin"
    inspector = "inspector"


class Priority(str, enum.Enum):
    high = "high"
    medium = "medium"
    low = "low"


class InspectionStatus(str, enum.Enum):
    pending = "pending"
    completed = "completed"


class InspectionResult(str, enum.Enum):
    normal = "normal"
    abnormal = "abnormal"


class WorkOrderStatus(str, enum.Enum):
    open = "open"
    timeout = "timeout"
    closed = "closed"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(200), nullable=False)
    role = Column(SAEnum(UserRole), nullable=False)
    display_name = Column(String(100), nullable=False)

    inspections = relationship("InspectionTask", back_populates="inspector")


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    device_code = Column(String(50), unique=True, nullable=False)
    device_name = Column(String(100), nullable=False)
    device_type = Column(String(50), nullable=False)
    location = Column(String(200), nullable=False)
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)

    inspections = relationship("InspectionTask", back_populates="device")


class InspectionTask(Base):
    __tablename__ = "inspection_tasks"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    inspector_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    planned_time = Column(DateTime, nullable=False)
    priority = Column(SAEnum(Priority), nullable=False)
    status = Column(SAEnum(InspectionStatus), default=InspectionStatus.pending)
    result = Column(SAEnum(InspectionResult), nullable=True)
    remark = Column(Text, nullable=True)
    image_path = Column(String(500), nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    device = relationship("Device", back_populates="inspections")
    inspector = relationship("User", back_populates="inspections")
    work_order = relationship("WorkOrder", back_populates="inspection_task", uselist=False)


class WorkOrder(Base):
    __tablename__ = "work_orders"

    id = Column(Integer, primary_key=True, index=True)
    inspection_task_id = Column(Integer, ForeignKey("inspection_tasks.id"), nullable=False)
    status = Column(SAEnum(WorkOrderStatus), default=WorkOrderStatus.open)
    priority = Column(SAEnum(Priority), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)

    inspection_task = relationship("InspectionTask", back_populates="work_order")

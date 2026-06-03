from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    username: str
    role: str
    display_name: str


class DeviceCreate(BaseModel):
    device_code: str
    device_name: str
    device_type: str
    location: str


class DeviceResponse(BaseModel):
    id: int
    device_code: str
    device_name: str
    device_type: str
    location: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class InspectionTaskCreate(BaseModel):
    device_id: int
    inspector_id: int
    planned_time: datetime
    priority: str


class InspectionSubmit(BaseModel):
    result: str
    remark: Optional[str] = None


class InspectionTaskResponse(BaseModel):
    id: int
    device_id: int
    inspector_id: int
    planned_time: datetime
    priority: str
    status: str
    result: Optional[str] = None
    remark: Optional[str] = None
    image_path: Optional[str] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    device: Optional[DeviceResponse] = None
    inspector_name: Optional[str] = None

    class Config:
        from_attributes = True


class WorkOrderResponse(BaseModel):
    id: int
    inspection_task_id: int
    status: str
    priority: str
    created_at: datetime
    closed_at: Optional[datetime] = None
    device_name: Optional[str] = None
    device_code: Optional[str] = None
    inspector_name: Optional[str] = None
    remark: Optional[str] = None

    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    total_devices: int
    pending_inspections: int
    abnormal_work_orders: int
    timeout_work_orders: int


class UserResponse(BaseModel):
    id: int
    username: str
    role: str
    display_name: str

    class Config:
        from_attributes = True

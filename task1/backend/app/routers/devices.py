from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import csv
import io
import re

from ..database import get_db
from ..models import Device, User, UserRole
from ..schemas import DeviceCreate, DeviceResponse, UserResponse
from ..auth import require_admin, get_current_user

DEVICE_CODE_PATTERN = re.compile(r'^[A-Za-z0-9][\w\-]{1,49}$')

router = APIRouter(prefix="/api/devices", tags=["devices"])


@router.get("", response_model=List[DeviceResponse])
def list_devices(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Device).order_by(Device.created_at.desc()).all()


@router.post("", response_model=DeviceResponse)
def create_device(device: DeviceCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    if not DEVICE_CODE_PATTERN.match(device.device_code):
        raise HTTPException(status_code=400, detail="设备编号格式错误，只允许字母、数字、下划线和短横线，长度2-50，且以字母或数字开头")

    existing = db.query(Device).filter(Device.device_code == device.device_code).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"设备编号 {device.device_code} 已存在")

    db_device = Device(**device.model_dump())
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    return db_device


@router.put("/{device_id}", response_model=DeviceResponse)
def update_device(device_id: int, device: DeviceCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    db_device = db.query(Device).filter(Device.id == device_id).first()
    if not db_device:
        raise HTTPException(status_code=404, detail="设备不存在")

    dup = db.query(Device).filter(Device.device_code == device.device_code, Device.id != device_id).first()
    if dup:
        raise HTTPException(status_code=400, detail=f"设备编号 {device.device_code} 已存在")

    for key, value in device.model_dump().items():
        setattr(db_device, key, value)
    db.commit()
    db.refresh(db_device)
    return db_device


@router.delete("/{device_id}")
def delete_device(device_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    db_device = db.query(Device).filter(Device.id == device_id).first()
    if not db_device:
        raise HTTPException(status_code=404, detail="设备不存在")
    db.delete(db_device)
    db.commit()
    return {"message": "删除成功"}


@router.post("/import")
def import_devices(file: UploadFile = File(...), db: Session = Depends(get_db), _: User = Depends(require_admin)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="请上传CSV文件")

    content = file.file.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))

    required_fields = {"device_code", "device_name", "device_type", "location"}
    if not required_fields.issubset(set(reader.fieldnames or [])):
        missing = required_fields - set(reader.fieldnames or [])
        raise HTTPException(status_code=400, detail=f"CSV缺少必填列: {', '.join(missing)}")

    errors = []
    success_count = 0
    seen_codes = set()
    for i, row in enumerate(reader, start=2):
        row_errors = []
        for field in required_fields:
            if not row.get(field, "").strip():
                row_errors.append(f"第{i}行: {field} 不能为空")

        if row_errors:
            errors.extend(row_errors)
            continue

        code = row["device_code"].strip()

        if not DEVICE_CODE_PATTERN.match(code):
            errors.append(f"第{i}行: 设备编号 '{code}' 格式错误（只允许字母、数字、下划线和短横线，长度2-50，以字母或数字开头）")
            continue

        if code in seen_codes:
            errors.append(f"第{i}行: 设备编号 {code} 在CSV中重复")
            continue
        seen_codes.add(code)

        existing = db.query(Device).filter(Device.device_code == code).first()
        if existing:
            errors.append(f"第{i}行: 设备编号 {code} 已存在")
            continue

        device = Device(
            device_code=code,
            device_name=row["device_name"].strip(),
            device_type=row["device_type"].strip(),
            location=row["location"].strip(),
        )
        db.add(device)
        success_count += 1

    db.commit()
    return {"success_count": success_count, "error_count": len(errors), "errors": errors[:20]}


@router.get("/inspectors", response_model=List[UserResponse])
def list_inspectors(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(User).filter(User.role == UserRole.inspector).all()

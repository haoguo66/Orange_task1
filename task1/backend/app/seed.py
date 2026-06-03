from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from .models import User, Device, InspectionTask, WorkOrder, UserRole, Priority, InspectionStatus, InspectionResult, WorkOrderStatus
from .auth import get_password_hash


def init_sample_data(db: Session):
    if db.query(User).first():
        return

    # Create users
    admin = User(username="admin", password_hash=get_password_hash("admin123"), role=UserRole.admin, display_name="管理员")
    inspector1 = User(username="inspector1", password_hash=get_password_hash("123456"), role=UserRole.inspector, display_name="张三")
    inspector2 = User(username="inspector2", password_hash=get_password_hash("123456"), role=UserRole.inspector, display_name="李四")
    db.add_all([admin, inspector1, inspector2])
    db.flush()

    # Create devices
    devices = [
        Device(device_code="DEV001", device_name="空调主机A", device_type="空调设备", location="1号楼3层"),
        Device(device_code="DEV002", device_name="配电柜B", device_type="电力设备", location="1号楼地下1层"),
        Device(device_code="DEV003", device_name="消防泵C", device_type="消防设备", location="2号楼地下2层"),
        Device(device_code="DEV004", device_name="电梯D", device_type="电梯设备", location="1号楼"),
        Device(device_code="DEV005", device_name="发电机E", device_type="电力设备", location="3号楼地下1层"),
    ]
    db.add_all(devices)
    db.flush()

    # Create inspection tasks
    now = datetime.utcnow()
    tasks = [
        InspectionTask(device_id=devices[0].id, inspector_id=inspector1.id, planned_time=now + timedelta(hours=2), priority=Priority.high),
        InspectionTask(device_id=devices[1].id, inspector_id=inspector1.id, planned_time=now + timedelta(hours=4), priority=Priority.medium),
        InspectionTask(device_id=devices[2].id, inspector_id=inspector2.id, planned_time=now + timedelta(hours=1), priority=Priority.high),
        InspectionTask(device_id=devices[3].id, inspector_id=inspector2.id, planned_time=now + timedelta(hours=6), priority=Priority.low),
        # Completed abnormal task (creates work order)
        InspectionTask(
            device_id=devices[4].id, inspector_id=inspector1.id, planned_time=now - timedelta(hours=3),
            priority=Priority.high, status=InspectionStatus.completed, result=InspectionResult.abnormal,
            remark="设备运行时有异常噪音", completed_at=now - timedelta(hours=2),
        ),
    ]
    db.add_all(tasks)
    db.flush()

    # Create work order for the abnormal task
    work_order = WorkOrder(
        inspection_task_id=tasks[4].id,
        priority=Priority.high,
        status=WorkOrderStatus.open,
        created_at=now - timedelta(hours=2),
    )
    db.add(work_order)

    db.commit()

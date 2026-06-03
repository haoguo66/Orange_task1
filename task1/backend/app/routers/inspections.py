from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import os
import uuid

from ..database import get_db
from ..models import InspectionTask, InspectionStatus, InspectionResult, WorkOrder, WorkOrderStatus, User, Priority
from ..schemas import InspectionTaskCreate, InspectionTaskResponse, InspectionSubmit
from ..auth import get_current_user, require_admin

router = APIRouter(prefix="/api/inspections", tags=["inspections"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("", response_model=List[InspectionTaskResponse])
def list_inspections(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(InspectionTask)
    if current_user.role.value == "inspector":
        query = query.filter(InspectionTask.inspector_id == current_user.id)
    tasks = query.order_by(InspectionTask.planned_time.desc()).all()

    result = []
    for task in tasks:
        resp = InspectionTaskResponse(
            id=task.id,
            device_id=task.device_id,
            inspector_id=task.inspector_id,
            planned_time=task.planned_time,
            priority=task.priority.value,
            status=task.status.value,
            result=task.result.value if task.result else None,
            remark=task.remark,
            image_path=task.image_path,
            completed_at=task.completed_at,
            created_at=task.created_at,
            device=task.device,
            inspector_name=task.inspector.display_name if task.inspector else None,
        )
        result.append(resp)
    return result


@router.post("", response_model=InspectionTaskResponse)
def create_inspection(task: InspectionTaskCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    db_task = InspectionTask(
        device_id=task.device_id,
        inspector_id=task.inspector_id,
        planned_time=task.planned_time,
        priority=Priority(task.priority),
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return InspectionTaskResponse(
        id=db_task.id,
        device_id=db_task.device_id,
        inspector_id=db_task.inspector_id,
        planned_time=db_task.planned_time,
        priority=db_task.priority.value,
        status=db_task.status.value,
        result=None,
        remark=None,
        image_path=None,
        completed_at=None,
        created_at=db_task.created_at,
        inspector_name=db_task.inspector.display_name if db_task.inspector else None,
    )


@router.post("/{task_id}/submit")
def submit_inspection(
    task_id: int,
    result: str = Form(...),
    remark: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = db.query(InspectionTask).filter(InspectionTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    if current_user.role.value == "inspector" and task.inspector_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权提交此任务")

    if task.status == InspectionStatus.completed:
        raise HTTPException(status_code=400, detail="任务已完成")

    image_path = None
    if image and image.filename:
        ext = os.path.splitext(image.filename)[1]
        filename = f"{uuid.uuid4().hex}{ext}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(image.file.read())
        image_path = f"/uploads/{filename}"

    task.result = InspectionResult(result)
    task.remark = remark
    task.image_path = image_path
    task.status = InspectionStatus.completed
    task.completed_at = datetime.utcnow()

    if result == "abnormal":
        work_order = WorkOrder(
            inspection_task_id=task.id,
            priority=task.priority,
            status=WorkOrderStatus.open,
        )
        db.add(work_order)

    db.commit()
    return {"message": "提交成功"}

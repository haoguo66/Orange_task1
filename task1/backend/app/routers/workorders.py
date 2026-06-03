from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from ..database import get_db
from ..models import WorkOrder, WorkOrderStatus, InspectionTask, User, Priority
from ..schemas import WorkOrderResponse
from ..auth import get_current_user

router = APIRouter(prefix="/api/workorders", tags=["workorders"])

TIMEOUT_HOURS = {
    Priority.high: 2,
    Priority.medium: 8,
    Priority.low: 24,
}


def check_and_update_timeout(order: WorkOrder):
    if order.status == WorkOrderStatus.open:
        timeout_hours = TIMEOUT_HOURS.get(order.priority, 24)
        if datetime.utcnow() > order.created_at + timedelta(hours=timeout_hours):
            order.status = WorkOrderStatus.timeout


@router.get("", response_model=List[WorkOrderResponse])
def list_work_orders(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    inspector_id: Optional[int] = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    # First update all open orders for timeout
    all_open = db.query(WorkOrder).filter(WorkOrder.status == WorkOrderStatus.open).all()
    for order in all_open:
        check_and_update_timeout(order)
    db.commit()

    query = db.query(WorkOrder)

    if status:
        query = query.filter(WorkOrder.status == WorkOrderStatus(status))
    if priority:
        query = query.filter(WorkOrder.priority == Priority(priority))
    if inspector_id:
        query = query.join(InspectionTask).filter(InspectionTask.inspector_id == inspector_id)

    orders = query.order_by(WorkOrder.created_at.desc()).all()

    result = []
    for order in orders:
        task = order.inspection_task
        result.append(WorkOrderResponse(
            id=order.id,
            inspection_task_id=order.inspection_task_id,
            status=order.status.value,
            priority=order.priority.value,
            created_at=order.created_at,
            closed_at=order.closed_at,
            device_name=task.device.device_name if task and task.device else None,
            device_code=task.device.device_code if task and task.device else None,
            inspector_name=task.inspector.display_name if task and task.inspector else None,
            remark=task.remark if task else None,
        ))
    return result


@router.put("/{order_id}/close")
def close_work_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="工单不存在")

    if current_user.role.value == "inspector":
        task = order.inspection_task
        if not task or task.inspector_id != current_user.id:
            raise HTTPException(status_code=403, detail="无权关闭此工单，只能关闭自己相关的工单")

    order.status = WorkOrderStatus.closed
    order.closed_at = datetime.utcnow()
    db.commit()
    return {"message": "工单已关闭"}

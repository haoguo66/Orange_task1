from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta

from ..database import get_db
from ..models import Device, InspectionTask, WorkOrder, InspectionStatus, WorkOrderStatus, Priority, User
from ..schemas import DashboardStats
from ..auth import get_current_user
from .workorders import TIMEOUT_HOURS

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    inspector_id: Optional[int] = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    # Update timeout status for all open work orders
    open_orders = db.query(WorkOrder).filter(WorkOrder.status == WorkOrderStatus.open).all()
    for order in open_orders:
        timeout_hours = TIMEOUT_HOURS.get(order.priority, 24)
        if datetime.utcnow() > order.created_at + timedelta(hours=timeout_hours):
            order.status = WorkOrderStatus.timeout
    db.commit()

    # Base queries with filters
    device_query = db.query(Device)
    inspection_query = db.query(InspectionTask).filter(InspectionTask.status == InspectionStatus.pending)
    workorder_query = db.query(WorkOrder)

    if priority:
        inspection_query = inspection_query.filter(InspectionTask.priority == Priority(priority))
        workorder_query = workorder_query.filter(WorkOrder.priority == Priority(priority))

    if inspector_id:
        inspection_query = inspection_query.filter(InspectionTask.inspector_id == inspector_id)
        workorder_query = workorder_query.join(InspectionTask).filter(InspectionTask.inspector_id == inspector_id)

    total_devices = device_query.count()
    pending_inspections = inspection_query.count()

    if status:
        abnormal_count = workorder_query.filter(WorkOrder.status == WorkOrderStatus(status)).count()
    else:
        abnormal_count = workorder_query.filter(WorkOrder.status.in_([WorkOrderStatus.open, WorkOrderStatus.timeout])).count()
    timeout_count = workorder_query.filter(WorkOrder.status == WorkOrderStatus.timeout).count()

    return DashboardStats(
        total_devices=total_devices,
        pending_inspections=pending_inspections,
        abnormal_work_orders=abnormal_count,
        timeout_work_orders=timeout_count,
    )

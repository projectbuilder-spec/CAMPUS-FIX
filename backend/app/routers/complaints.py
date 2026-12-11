from datetime import datetime, timedelta, timezone
from typing import Optional
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.models import (
    User, Complaint, ComplaintCategory, ComplaintComment,
    ComplaintAssignment, ComplaintStatusHistory, ComplaintFeedback,
    MaintenanceTask, Notification, AuditLog
)
from app.schemas.schemas import (
    ComplaintCreate, ComplaintStatusUpdate, ComplaintAssign,
    ComplaintCommentCreate, ComplaintFeedbackCreate
)
from app.services.ai_service import analyze_complaint_text, analyze_issue_image_stub

router = APIRouter(prefix="/api/complaints", tags=["Complaints"])

VALID_STATUSES = [
    "SUBMITTED", "UNDER REVIEW", "VERIFIED", "ASSIGNED",
    "IN PROGRESS", "RESOLVED", "CLOSED", "REOPENED"
]


@router.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    return db.query(ComplaintCategory).filter(ComplaintCategory.is_deleted == False).all()


@router.post("")
def create_complaint(
    payload: ComplaintCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    recent = db.query(Complaint).filter(Complaint.is_deleted == False).order_by(Complaint.created_at.desc()).limit(30).all()
    ai_info = analyze_complaint_text(payload.title, payload.description, recent)
    code = f"CMP-JNNCE-{uuid.uuid4().hex[:6].upper()}"

    complaint = Complaint(
        complaint_code=code,
        reporter_id=current_user.id,
        is_anonymous=payload.is_anonymous,
        category=payload.category,
        subcategory=payload.subcategory,
        title=payload.title,
        description=payload.description,
        building_name=payload.building_name,
        floor=payload.floor,
        room_number=payload.room_number,
        department_id=payload.department_id,
        priority=payload.priority.upper(),
        status="SUBMITTED",
        ai_suggested_category=ai_info["ai_suggested_category"],
        ai_suggested_priority=ai_info["ai_suggested_priority"],
        ai_summary=ai_info["ai_summary"],
    )
    db.add(complaint)
    db.flush()

    db.add(ComplaintStatusHistory(
        complaint_id=complaint.id,
        old_status=None,
        new_status="SUBMITTED",
        changed_by=current_user.id,
        remarks="Complaint submitted",
    ))
    db.add(AuditLog(user_id=current_user.id, action="COMPLAINT_CREATED", resource_type="complaint", resource_id=code))
    db.commit()
    db.refresh(complaint)

    return {"complaint": complaint, "ai_intelligence": ai_info}


@router.get("")
def list_complaints(
    status: Optional[str] = None,
    category: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Complaint).filter(Complaint.is_deleted == False)
    role = current_user.role.name

    if role == "student":
        query = query.filter(Complaint.reporter_id == current_user.id)
    elif role == "maintenance":
        assigned_ids = [
            a.complaint_id for a in db.query(ComplaintAssignment).filter(ComplaintAssignment.staff_id == current_user.id).all()
        ]
        query = query.filter(Complaint.id.in_(assigned_ids)) if assigned_ids else query.filter(Complaint.id == -1)

    if status:
        query = query.filter(Complaint.status == status)
    if category:
        query = query.filter(Complaint.category == category)
    if priority:
        query = query.filter(Complaint.priority == priority)
    if search:
        like = f"%{search}%"
        query = query.filter((Complaint.title.ilike(like)) | (Complaint.complaint_code.ilike(like)))

    return query.order_by(Complaint.created_at.desc()).all()


@router.get("/{complaint_id}")
def get_complaint_detail(
    complaint_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    c = db.query(Complaint).filter(Complaint.id == complaint_id, Complaint.is_deleted == False).first()
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    if current_user.role.name == "student" and c.reporter_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this complaint")

    return {
        "complaint": c,
        "comments": c.comments,
        "status_history": c.status_history,
        "assignments": c.assignments,
        "feedback": c.feedback,
    }


@router.patch("/{complaint_id}/status")
def update_complaint_status(
    complaint_id: int,
    payload: ComplaintStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    c = db.query(Complaint).filter(Complaint.id == complaint_id, Complaint.is_deleted == False).first()
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    new_status = payload.status.upper()
    if new_status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Invalid status. Allowed: {VALID_STATUSES}")

    role = current_user.role.name
    if role == "student":
        if new_status != "REOPENED" or c.reporter_id != current_user.id:
            raise HTTPException(status_code=403, detail="Students can only reopen their own unresolved complaints")

    old_status = c.status
    c.status = new_status
    if new_status == "RESOLVED":
        c.resolved_at = datetime.now(timezone.utc)

    db.add(ComplaintStatusHistory(
        complaint_id=c.id,
        old_status=old_status,
        new_status=new_status,
        changed_by=current_user.id,
        remarks=payload.remarks,
    ))
    db.add(Notification(
        user_id=c.reporter_id,
        title=f"Complaint {c.complaint_code} Updated",
        message=f"Status changed from {old_status} to {new_status}.",
        link=f"/complaints/{c.id}",
    ))
    db.add(AuditLog(user_id=current_user.id, action="COMPLAINT_STATUS_UPDATED", resource_type="complaint", resource_id=c.complaint_code, details={"old": old_status, "new": new_status}))
    db.commit()
    db.refresh(c)
    return c


@router.post("/{complaint_id}/assign")
def assign_complaint(
    complaint_id: int,
    payload: ComplaintAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "faculty"])),
):
    c = db.query(Complaint).filter(Complaint.id == complaint_id, Complaint.is_deleted == False).first()
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    staff = db.query(User).filter(User.id == payload.staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff user not found")

    assignment = ComplaintAssignment(
        complaint_id=c.id,
        staff_id=staff.id,
        assigned_by=current_user.id,
        notes=payload.notes,
    )
    db.add(assignment)
    db.add(MaintenanceTask(complaint_id=c.id, staff_id=staff.id, status="ASSIGNED"))

    old_status = c.status
    c.status = "ASSIGNED"
    c.resolution_deadline = datetime.now(timezone.utc) + timedelta(hours=payload.resolution_deadline_hours)

    db.add(ComplaintStatusHistory(
        complaint_id=c.id,
        old_status=old_status,
        new_status="ASSIGNED",
        changed_by=current_user.id,
        remarks=f"Assigned to {staff.full_name}",
    ))
    db.add(Notification(
        user_id=staff.id,
        title=f"New Maintenance Task: {c.complaint_code}",
        message=f"{c.title} ({c.building_name or 'Campus'})",
        link=f"/tasks/{c.id}",
    ))
    db.commit()
    return {"message": "Assigned successfully", "complaint_code": c.complaint_code, "assigned_to": staff.full_name}


@router.post("/{complaint_id}/comments")
def add_comment(
    complaint_id: int,
    payload: ComplaintCommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    c = db.query(Complaint).filter(Complaint.id == complaint_id, Complaint.is_deleted == False).first()
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    comment = ComplaintComment(
        complaint_id=c.id,
        author_id=current_user.id,
        content=payload.content,
        is_internal=payload.is_internal and current_user.role.name in ["admin", "faculty", "maintenance"],
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@router.post("/{complaint_id}/feedback")
def submit_feedback(
    complaint_id: int,
    payload: ComplaintFeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    c = db.query(Complaint).filter(Complaint.id == complaint_id, Complaint.is_deleted == False).first()
    if not c or c.reporter_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the reporter can rate this complaint")

    fb = ComplaintFeedback(complaint_id=c.id, rating=payload.rating, comment=payload.comment)
    db.add(fb)
    db.commit()
    return {"message": "Thank you for your feedback"}


@router.post("/vision-analyze")
async def vision_analyze(file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
    return analyze_issue_image_stub(file.filename or "issue.jpg")

import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.models import (
    User, Department, Building, Facility, FacilityBooking,
    Announcement, Notification, LostItem, FoundItem, ItemClaim,
    HostelBuilding, MessMenu, CanteenItem, TransportRoute, TransportStop,
    LibraryBook, BookReservation, PlacementOpportunity, MarketplaceListing,
    Club, Event, EventRegistration, Feedback, AIConversation, Complaint, AuditLog
)
from app.schemas.schemas import (
    AnnouncementCreate, LostFoundCreate, ClaimCreate,
    FacilityBookingCreate, FeedbackCreate, AIChatRequest, MarketplaceCreate
)
from app.services.ai_service import campus_rag_chat, admin_nl_query

router = APIRouter(prefix="/api/campus", tags=["Campus Modules"])


# --- ANNOUNCEMENTS & NOTIFICATIONS ---

@router.get("/announcements")
def list_announcements(db: Session = Depends(get_db)):
    return db.query(Announcement).filter(Announcement.is_deleted == False).order_by(Announcement.created_at.desc()).all()


@router.post("/announcements")
def create_announcement(
    payload: AnnouncementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "faculty"])),
):
    ann = Announcement(
        title=payload.title,
        content=payload.content,
        category=payload.category,
        priority=payload.priority,
        department_id=payload.department_id,
        author_id=current_user.id,
    )
    db.add(ann)
    db.commit()
    db.refresh(ann)
    return ann


@router.get("/notifications")
def list_notifications(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Notification).filter(Notification.user_id == current_user.id).order_by(Notification.created_at.desc()).limit(30).all()


@router.patch("/notifications/{notif_id}/read")
def mark_notification_read(notif_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    n = db.query(Notification).filter(Notification.id == notif_id, Notification.user_id == current_user.id).first()
    if n:
        n.is_read = True
        db.commit()
    return {"ok": True}


# --- DEPARTMENTS, BUILDINGS, MAP, FACILITIES ---

@router.get("/departments")
def list_departments(db: Session = Depends(get_db)):
    return db.query(Department).filter(Department.is_deleted == False).all()


@router.get("/buildings")
def list_buildings(db: Session = Depends(get_db)):
    return db.query(Building).filter(Building.is_deleted == False).all()


@router.get("/facilities")
def list_facilities(db: Session = Depends(get_db)):
    return db.query(Facility).filter(Facility.is_deleted == False, Facility.is_active == True).all()


@router.get("/bookings")
def list_bookings(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(FacilityBooking).filter(FacilityBooking.is_deleted == False)
    if current_user.role.name == "student":
        q = q.filter(FacilityBooking.requester_id == current_user.id)
    return q.order_by(FacilityBooking.created_at.desc()).all()


@router.post("/bookings")
def create_booking(payload: FacilityBookingCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    conflict = db.query(FacilityBooking).filter(
        FacilityBooking.facility_id == payload.facility_id,
        FacilityBooking.booking_date == payload.booking_date,
        FacilityBooking.status == "APPROVED",
    ).first()
    if conflict:
        raise HTTPException(status_code=409, detail="Facility already booked on this date")
    b = FacilityBooking(
        facility_id=payload.facility_id,
        requester_id=current_user.id,
        booking_date=payload.booking_date,
        start_time=payload.start_time,
        end_time=payload.end_time,
        purpose=payload.purpose,
    )
    db.add(b)
    db.commit()
    db.refresh(b)
    return b


@router.patch("/bookings/{booking_id}/status")
def update_booking_status(booking_id: int, status: str, db: Session = Depends(get_db), current_user: User = Depends(require_roles(["admin", "faculty"]))):
    b = db.query(FacilityBooking).filter(FacilityBooking.id == booking_id).first()
    if not b:
        raise HTTPException(status_code=404, detail="Booking not found")
    b.status = status.upper()
    db.commit()
    return b


# --- LOST & FOUND ---

@router.get("/lost-found")
def list_lost_found(db: Session = Depends(get_db)):
    lost = db.query(LostItem).filter(LostItem.is_deleted == False).order_by(LostItem.created_at.desc()).all()
    found = db.query(FoundItem).filter(FoundItem.is_deleted == False).order_by(FoundItem.created_at.desc()).all()
    return {"lost": lost, "found": found}


@router.post("/lost-found")
def report_lost_found(payload: LostFoundCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if payload.item_type.upper() == "LOST":
        item = LostItem(
            reporter_id=current_user.id,
            title=payload.title,
            category=payload.category,
            description=payload.description,
            location_lost=payload.location,
            date_lost=payload.date_str,
        )
    else:
        item = FoundItem(
            reporter_id=current_user.id,
            title=payload.title,
            category=payload.category,
            description=payload.description,
            location_found=payload.location,
            date_found=payload.date_str,
        )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.post("/lost-found/claim")
def claim_found_item(payload: ClaimCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    claim = ItemClaim(found_item_id=payload.found_item_id, claimant_id=current_user.id, verification_details=payload.verification_details)
    db.add(claim)
    db.commit()
    return {"message": "Claim submitted for admin verification"}


# --- HOSTEL, CANTEEN, TRANSPORT, LIBRARY ---

@router.get("/hostels")
def get_hostels(db: Session = Depends(get_db)):
    official_hostels = [
        ("Krishna Hostel (2 Sharing)", "Boys — 2 Sharing", 60),
        ("Tunga Hostel (3 Member Sharing)", "Boys — 3 Member Sharing", 60),
        ("Sharavathi Hostel (1 Single Sharing)", "1 Single Sharing", 50),
        ("Bhadra Hostel (1st Year Freshers)", "Freshers (1st Year)", 60),
    ]
    existing = db.query(HostelBuilding).filter(HostelBuilding.is_deleted == False).all()
    existing_names = {h.name for h in existing}
    official_names = {h[0] for h in official_hostels}
    if existing_names != official_names:
        for h in existing:
            if h.name not in official_names:
                h.is_deleted = True
        for name, htype, rooms in official_hostels:
            if name not in existing_names:
                db.add(HostelBuilding(name=name, hostel_type=htype, warden_name="Configured by Admin", total_rooms=rooms))
        db.commit()
    return {
        "hostels": db.query(HostelBuilding).filter(HostelBuilding.is_deleted == False).all(),
        "mess_menu": db.query(MessMenu).filter(MessMenu.is_deleted == False).all(),
    }


@router.get("/canteen")
def get_canteen(db: Session = Depends(get_db)):
    return db.query(CanteenItem).filter(CanteenItem.is_deleted == False).all()


@router.get("/transport")
def get_transport(db: Session = Depends(get_db)):
    routes = db.query(TransportRoute).filter(TransportRoute.is_deleted == False).all()
    stops = db.query(TransportStop).filter(TransportStop.is_deleted == False).all()
    official_info = {
        "academic_year": "2026-27",
        "contacts": {
            "chairman": "Rabinandan J, Asst Prof., Dept. of Civil Engg.",
            "supervisor": "Praveen Kumar — 7019906292",
            "maintenance": "Neelakanta M E — 92439 92119",
            "email": "chairman_transport@jnnce.ac.in",
        },
        "timings_table": [
            {"bhadravathi": "07:15 AM", "shivamogga": "07:45 AM", "class_time": "08:25 AM Class"},
            {"bhadravathi": "09:10 AM", "shivamogga": "10:00 AM", "class_time": "10:45 AM Class"},
            {"bhadravathi": "-", "shivamogga": "02:05 PM", "class_time": "02:30 PM Class"},
        ],
        "campus_departures": {
            "shivamogga": "Monday to Friday: 12:45 PM, 01:45 PM & 05:30 PM",
            "bhadravathi": "Monday to Friday: 01:45 PM & 05:40 PM",
        },
        "official_routes": [
            {"name": "Sahyadri College to JNNCE", "stops": "Sahyadri College, Sandal Colony, Mahadevi Theatre, Shankar Mutt, Sheshadripuram, Mahaveera Circle, Kamala Nursing Home, Parvathi Nursing Home, Ashwathnagar, College"},
            {"name": "Marigaddige to JNNCE", "stops": "Marigaddige, Kote Police Station, Krishna Cafe, Amer Amhed Circle, Gopi Circle, Shivamogga Optical Circle, Jail Circle, Z.P. Office, Kamala Nursing Home, Parvathi Nursing Home, Navule, College"},
            {"name": "Gopala Gowda Extension to JNNCE", "stops": "Mahindra Show Room, Good Luck Circle, I.T. Office, More Circle, Sagar Road Cross, Katte Subbanna Kalyana Mantapa Cross, Damodara Colony Cross, APMC Road, 60 ft. Road Cross, DVS, 1 Auto Stand, Laxmi Talkies, Nirmala Nursing Home, Gandhi Nagar, Parvathi Nursing Home, Ashwathnagara, Navule, College"},
            {"name": "Tempo Stand to JNNCE", "stops": "Kamath Petrol Bunk, Tempo Stand, Bus Stand, Mc.Gann Gate, Circuit House Circle, Sharavathi Nagar, 60ft. Road, Vinobanagar 1st Auto Stand, Laxmi Theater, Gandhi Nagar, Parvathi Nursing Home, Navule, College"},
            {"name": "Gopala to JNNCE", "stops": "Gopi Shetty Koppa Cross, City Bus stop, Double Road Cross, Vijaya Nagara, Droupadamma Circle, Circuit House Circle, Doctors Quarters, Jail Circle, Z.P. Office, Kamala Nursing Home, Parvathi Nursing Home, Navule, College"},
            {"name": "Girls Hostel to JNNCE (Only for Girls)", "stops": "Girls Hostel, Navule, College"},
            {"name": "Ragigudda Circle to JNNCE", "stops": "Ragigudda Circle, Nexa Service Station Cross, Sangolli Rayanna Circle, K.E.B Circle, Tank Mohalla, Mahaveer Circle, Shivamurthy Circle, Kamala Nursing Home, Parvathi Nursing Home, Ashwath Nagara, Navule, Ganapathi Temple, College"},
            {"name": "Sahyadri Colony to JNNCE", "stops": "Sahyadri Colony, Devraj Urs Badavane, P&T Colony Cross, Kashi Pura Cross, Kashipura Arch, Professor Park, Kariyanna Building, Savi Bakery, Police Chowkey, DVS, 1st Auto Stand, Bommanakatte Railway Gate, LBS Nagar, JNNCE"},
            {"name": "Karnataka Sangha to JNNCE", "stops": "Karnataka Sangha, S.N. Market, Gopicircle, J.P.N. Road, Ganapathi Temple, Jyothi Garden, Jail Circle, Z.P. Office, Kamala Nursing Home, Parvathi Nursing Home, Ashwath Nagara, Navule, College"},
            {"name": "Bommanakatte to JNNCE (Only for 8:25 AM Class)", "stops": "Navule, Govt. Boys Hostel, Bommanakatte Last Bus Stop, Kirti Nagar, College"},
            {"name": "Shakthi Dhama Entrance Gate to JNNCE", "stops": "Shakthi Dhama Entrance Gate, BCM Hostel, Gadikoppa Bus Stop, Mahindra Show Room, Alkola Circle, Katte Subbanna Kalyana Mantapa Cross, Damodara Colony Cross, APMC Road, 60 ft. Road Cross, 1 Auto Stand, Laxmi Talkies, Nirmala Nursing Home, Gandhi Nagar, Parvathi Nursing Home, Ashwathnagara, Navule, College"},
            {"name": "Bhadravathi to JNNCE", "stops": "Siddapura (Bypass), Military Camp Circle, Ujjanipura, MPM Hospital, MPM Circle, Sir. M.V. College, VISL Hospital, Jayashree Circle, Bachelors Quarters, Bus Stand, Siddharudanagar, Urdu School, Rangappa Circle, Madhavachar Circle, Market, Hutha Colony and College"},
        ],
    }
    return {"routes": routes, "stops": stops, "official_info": official_info}


@router.get("/library")
def get_library(q: str = "", db: Session = Depends(get_db)):
    query = db.query(LibraryBook).filter(LibraryBook.is_deleted == False)
    if q:
        query = query.filter((LibraryBook.title.ilike(f"%{q}%")) | (LibraryBook.author.ilike(f"%{q}%")))
    return query.all()


@router.post("/library/{book_id}/reserve")
def reserve_book(book_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    book = db.query(LibraryBook).filter(LibraryBook.id == book_id).first()
    if not book or book.available_copies < 1:
        raise HTTPException(status_code=400, detail="Book not available")
    book.available_copies -= 1
    res = BookReservation(book_id=book.id, user_id=current_user.id)
    db.add(res)
    db.commit()
    return {"message": "Book reserved"}


# --- EVENTS, CLUBS, PLACEMENT, MARKETPLACE, FEEDBACK ---

@router.get("/events")
def get_events(db: Session = Depends(get_db)):
    return {
        "events": db.query(Event).filter(Event.is_deleted == False).order_by(Event.created_at.desc()).all(),
        "clubs": db.query(Club).filter(Club.is_deleted == False).all(),
    }


@router.post("/events")
def create_event(
    payload: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "faculty"])),
):
    ev = Event(
        title=payload.get("title", "Untitled Event"),
        event_type=payload.get("event_type", "Seminar"),
        description=payload.get("description", ""),
        venue=payload.get("venue", "JNNCE Campus"),
        event_date=payload.get("event_date", ""),
        capacity=int(payload.get("capacity", 100)),
        organizer_id=current_user.id,
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)
    return ev


@router.post("/events/{event_id}/register")
def register_event(event_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reg = EventRegistration(event_id=event_id, user_id=current_user.id, qr_token=f"JNNCE-EVT-{uuid.uuid4().hex[:8].upper()}")
    db.add(reg)
    db.commit()
    return {"message": "Registered successfully", "qr_token": reg.qr_token}


@router.get("/placements")
def get_placements(db: Session = Depends(get_db)):
    opportunities = db.query(PlacementOpportunity).filter(PlacementOpportunity.is_deleted == False).all()
    analysis = {
        "year_wise": [
            {"year": "2022–23", "offers": "Historical report available", "highest": "₹24 LPA (reported)"},
            {"year": "2023–24", "offers": "657", "highest": "₹26 LPA"},
            {"year": "2024–25", "offers": "818", "highest": "₹27 LPA"},
        ],
        "nirf_aicte": [
            {"year": "2023", "graduating": 619, "placed": 417, "median": "₹3.72 LPA"},
            {"year": "2024", "graduating": 638, "placed": 447, "median": "₹3.50 LPA"},
            {"year": "2025", "graduating": 823, "placed": 375, "median": "₹3.80 LPA"},
        ],
        "recruiters": [
            "TCS", "Infosys", "Deloitte", "Texas Instruments", "Wipro",
            "Cognizant", "Bosch", "IBM", "Tata Elxsi", "UST",
            "Mu Sigma", "BETSOL", "Suzlon", "Barracuda Networks"
        ],
        "branch_wise_2024_25": [
            {"branch": "CSE", "percentage": "71.43%"},
            {"branch": "AIML", "percentage": "71.43%"},
            {"branch": "ETE", "percentage": "61.11%"},
            {"branch": "ISE", "percentage": "59.52%"},
            {"branch": "Mechanical", "percentage": "41.94%"},
            {"branch": "EEE", "percentage": "41.30%"},
            {"branch": "Civil", "percentage": "34.85%"},
            {"branch": "ECE", "percentage": "29.63%"},
        ],
        "notes": [
            "Highest package increased from ₹24 LPA (2022–23) to ₹27 LPA (2024–25).",
            "Median salary is around ₹3.50–₹3.80 LPA in NIRF/AICTE reporting.",
            "Job offers are not the same as unique students placed (one student can receive multiple offers).",
        ],
    }
    return {"opportunities": opportunities, "analysis": analysis}


@router.get("/marketplace")
def get_marketplace(db: Session = Depends(get_db)):
    return db.query(MarketplaceListing).filter(MarketplaceListing.is_deleted == False, MarketplaceListing.status == "ACTIVE").all()


@router.post("/marketplace")
def create_listing(payload: MarketplaceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    item = MarketplaceListing(seller_id=current_user.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/feedback")
def get_feedback(db: Session = Depends(get_db)):
    return db.query(Feedback).filter(Feedback.is_deleted == False).order_by(Feedback.upvotes.desc()).all()


@router.post("/feedback")
def submit_campus_feedback(payload: FeedbackCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    fb = Feedback(user_id=current_user.id, **payload.model_dump())
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return fb


@router.post("/feedback/{fb_id}/upvote")
def upvote_feedback(fb_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    fb = db.query(Feedback).filter(Feedback.id == fb_id).first()
    if fb:
        fb.upvotes += 1
        db.commit()
    return {"upvotes": fb.upvotes if fb else 0}


# --- AI ASSISTANT & ADMIN ANALYTICS ---

@router.post("/ai/chat")
def ai_chat(payload: AIChatRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reply, sources = campus_rag_chat(payload.prompt, db)
    conv = AIConversation(user_id=current_user.id, prompt=payload.prompt, response=reply, sources=sources)
    db.add(conv)
    db.commit()
    return {"response": reply, "sources": sources}


@router.post("/ai/admin-query")
def ai_admin_assistant(
    payload: AIChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "faculty"])),
):
    return admin_nl_query(payload.prompt, db)


@router.get("/analytics/overview")
def analytics_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "faculty"])),
):
    total_complaints = db.query(Complaint).filter(Complaint.is_deleted == False).count()
    resolved = db.query(Complaint).filter(Complaint.is_deleted == False, Complaint.status.in_(["RESOLVED", "CLOSED"])).count()
    pending = total_complaints - resolved
    total_users = db.query(User).filter(User.is_deleted == False).count()

    by_category = [
        {"name": cat, "count": cnt}
        for cat, cnt in db.query(Complaint.category, func.count(Complaint.id)).filter(Complaint.is_deleted == False).group_by(Complaint.category).all()
    ]
    by_status = [
        {"name": st, "count": cnt}
        for st, cnt in db.query(Complaint.status, func.count(Complaint.id)).filter(Complaint.is_deleted == False).group_by(Complaint.status).all()
    ]
    by_building = [
        {"name": b or "Unspecified", "count": cnt}
        for b, cnt in db.query(Complaint.building_name, func.count(Complaint.id)).filter(Complaint.is_deleted == False).group_by(Complaint.building_name).all()
    ]

    return {
        "kpis": {
            "total_complaints": total_complaints,
            "resolved_complaints": resolved,
            "pending_complaints": pending,
            "total_users": total_users,
        },
        "by_category": by_category,
        "by_status": by_status,
        "by_building": by_building,
    }


@router.get("/admin/staff")
def list_maintenance_staff(db: Session = Depends(get_db), current_user: User = Depends(require_roles(["admin", "faculty"]))):
    staff_users = db.query(User).join(User.role).filter(User.is_deleted == False, User.role.has(name="maintenance")).all()
    return [{"id": u.id, "full_name": u.full_name, "email": u.email} for u in staff_users]


@router.get("/admin/audit-logs")
def list_audit_logs(db: Session = Depends(get_db), current_user: User = Depends(require_roles(["admin"]))):
    return db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(50).all()

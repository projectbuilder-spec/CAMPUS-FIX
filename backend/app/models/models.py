from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, Float, ForeignKey,
    JSON, UniqueConstraint, Index
)
from sqlalchemy.orm import relationship
from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class TimestampMixin:
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)


# --- RBAC & USERS ---

class Role(Base, TimestampMixin):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, index=True)  # student, faculty, maintenance, admin
    description = Column(String(255))
    users = relationship("User", back_populates="role")


class Permission(Base, TimestampMixin):
    __tablename__ = "permissions"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(100), unique=True, nullable=False)
    description = Column(String(255))
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=True)


class User(Base, TimestampMixin):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(150), nullable=False)
    phone = Column(String(20), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    points = Column(Integer, default=0, nullable=False)

    role = relationship("Role", back_populates="users")
    student_profile = relationship("StudentProfile", back_populates="user", uselist=False)
    faculty_profile = relationship("FacultyProfile", back_populates="user", uselist=False)
    staff_profile = relationship("StaffProfile", back_populates="user", uselist=False)


class Department(Base, TimestampMixin):
    __tablename__ = "departments"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(150), nullable=False)
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=True)
    hod_name = Column(String(150), nullable=True)


class Semester(Base, TimestampMixin):
    __tablename__ = "semesters"
    id = Column(Integer, primary_key=True, index=True)
    number = Column(Integer, nullable=False)
    academic_year = Column(String(20), nullable=False)


class Section(Base, TimestampMixin):
    __tablename__ = "sections"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(10), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    semester_id = Column(Integer, ForeignKey("semesters.id"), nullable=False)


class StudentProfile(Base, TimestampMixin):
    __tablename__ = "student_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    usn = Column(String(30), unique=True, nullable=False, index=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    branch = Column(String(100), nullable=True)
    semester = Column(Integer, nullable=True)
    section = Column(String(10), nullable=True)
    academic_year = Column(String(20), nullable=True)
    hostel_resident = Column(Boolean, default=False)
    transport_user = Column(Boolean, default=False)

    user = relationship("User", back_populates="student_profile")
    department = relationship("Department")


class FacultyProfile(Base, TimestampMixin):
    __tablename__ = "faculty_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    employee_id = Column(String(30), unique=True, nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    designation = Column(String(100), nullable=True)
    office_room = Column(String(50), nullable=True)

    user = relationship("User", back_populates="faculty_profile")
    department = relationship("Department")


class StaffProfile(Base, TimestampMixin):
    __tablename__ = "staff_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    staff_code = Column(String(30), unique=True, nullable=False)
    specialty = Column(String(100), nullable=False)  # Electrical, Plumbing, IT, Civil, Housekeeping
    assigned_building_id = Column(Integer, ForeignKey("buildings.id"), nullable=True)

    user = relationship("User", back_populates="staff_profile")


# --- CAMPUS INFRASTRUCTURE ---

class Building(Base, TimestampMixin):
    __tablename__ = "buildings"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    map_x = Column(Float, nullable=True)
    map_y = Column(Float, nullable=True)
    is_accessible = Column(Boolean, default=True)
    qr_code = Column(String(100), nullable=True)


class Floor(Base, TimestampMixin):
    __tablename__ = "floors"
    id = Column(Integer, primary_key=True, index=True)
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=False)
    floor_number = Column(Integer, nullable=False)
    name = Column(String(50), nullable=False)


class Room(Base, TimestampMixin):
    __tablename__ = "rooms"
    id = Column(Integer, primary_key=True, index=True)
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=False)
    floor_id = Column(Integer, ForeignKey("floors.id"), nullable=True)
    room_number = Column(String(50), nullable=False)
    room_type = Column(String(50), nullable=False)  # Classroom, Lab, Office, Seminar Hall
    capacity = Column(Integer, nullable=True)


class Facility(Base, TimestampMixin):
    __tablename__ = "facilities"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    facility_type = Column(String(80), nullable=False)  # Seminar Hall, Auditorium, Lab, Sports, Projector
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=True)
    capacity = Column(Integer, nullable=True)
    requires_approval = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)


# --- COMPLAINT & MAINTENANCE SYSTEM ---

class ComplaintCategory(Base, TimestampMixin):
    __tablename__ = "complaint_categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)  # Infrastructure, Electrical, Water & Sanitation, Academic, Hostel, Campus
    subcategories = Column(JSON, default=list)
    default_sla_hours = Column(Integer, default=48)


class Complaint(Base, TimestampMixin):
    __tablename__ = "complaints"
    id = Column(Integer, primary_key=True, index=True)
    complaint_code = Column(String(30), unique=True, nullable=False, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_anonymous = Column(Boolean, default=False)
    category = Column(String(100), nullable=False, index=True)
    subcategory = Column(String(100), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=True)
    building_name = Column(String(150), nullable=True)
    floor = Column(String(30), nullable=True)
    room_number = Column(String(50), nullable=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    priority = Column(String(20), default="MEDIUM", nullable=False, index=True)  # LOW, MEDIUM, HIGH, CRITICAL
    status = Column(String(30), default="SUBMITTED", nullable=False, index=True)
    # SUBMITTED -> UNDER REVIEW -> VERIFIED -> ASSIGNED -> IN PROGRESS -> RESOLVED -> CLOSED (or REOPENED)
    ai_suggested_category = Column(String(100), nullable=True)
    ai_suggested_priority = Column(String(20), nullable=True)
    ai_summary = Column(Text, nullable=True)
    ai_vision_tags = Column(JSON, nullable=True)
    resolution_deadline = Column(DateTime(timezone=True), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    is_escalated = Column(Boolean, default=False)
    duplicate_of_id = Column(Integer, ForeignKey("complaints.id"), nullable=True)

    reporter = relationship("User", foreign_keys=[reporter_id])
    attachments = relationship("ComplaintAttachment", back_populates="complaint")
    comments = relationship("ComplaintComment", back_populates="complaint")
    assignments = relationship("ComplaintAssignment", back_populates="complaint")
    status_history = relationship("ComplaintStatusHistory", back_populates="complaint")
    feedback = relationship("ComplaintFeedback", back_populates="complaint", uselist=False)


class ComplaintAttachment(Base, TimestampMixin):
    __tablename__ = "complaint_attachments"
    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    file_url = Column(String(500), nullable=False)
    attachment_type = Column(String(30), default="BEFORE")  # BEFORE, AFTER
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    complaint = relationship("Complaint", back_populates="attachments")


class ComplaintComment(Base, TimestampMixin):
    __tablename__ = "complaint_comments"
    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    is_internal = Column(Boolean, default=False)
    complaint = relationship("Complaint", back_populates="comments")
    author = relationship("User")


class ComplaintAssignment(Base, TimestampMixin):
    __tablename__ = "complaint_assignments"
    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    staff_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    notes = Column(Text, nullable=True)
    complaint = relationship("Complaint", back_populates="assignments")
    staff = relationship("User", foreign_keys=[staff_id])


class ComplaintStatusHistory(Base, TimestampMixin):
    __tablename__ = "complaint_status_history"
    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    old_status = Column(String(30), nullable=True)
    new_status = Column(String(30), nullable=False)
    changed_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    remarks = Column(Text, nullable=True)
    complaint = relationship("Complaint", back_populates="status_history")


class ComplaintFeedback(Base, TimestampMixin):
    __tablename__ = "complaint_feedback"
    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), unique=True, nullable=False)
    rating = Column(Integer, nullable=False)  # 1-5
    comment = Column(Text, nullable=True)
    complaint = relationship("Complaint", back_populates="feedback")


class MaintenanceTask(Base, TimestampMixin):
    __tablename__ = "maintenance_tasks"
    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    staff_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(30), default="ASSIGNED")  # ASSIGNED, ACCEPTED, IN_PROGRESS, COMPLETED
    materials_used = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    complaint = relationship("Complaint")
    staff = relationship("User")


# --- LOST & FOUND ---

class LostItem(Base, TimestampMixin):
    __tablename__ = "lost_items"
    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(150), nullable=False)
    category = Column(String(80), nullable=False)
    description = Column(Text, nullable=False)
    location_lost = Column(String(150), nullable=False)
    date_lost = Column(String(30), nullable=False)
    image_url = Column(String(500), nullable=True)
    status = Column(String(30), default="OPEN")  # OPEN, MATCHED, RESOLVED


class FoundItem(Base, TimestampMixin):
    __tablename__ = "found_items"
    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(150), nullable=False)
    category = Column(String(80), nullable=False)
    description = Column(Text, nullable=False)
    location_found = Column(String(150), nullable=False)
    date_found = Column(String(30), nullable=False)
    image_url = Column(String(500), nullable=True)
    status = Column(String(30), default="AVAILABLE")  # AVAILABLE, CLAIMED, RETURNED


class ItemClaim(Base, TimestampMixin):
    __tablename__ = "item_claims"
    id = Column(Integer, primary_key=True, index=True)
    found_item_id = Column(Integer, ForeignKey("found_items.id"), nullable=False)
    claimant_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    verification_details = Column(Text, nullable=False)
    status = Column(String(30), default="PENDING")  # PENDING, APPROVED, REJECTED, COLLECTED


# --- COMMUNICATION ---

class Announcement(Base, TimestampMixin):
    __tablename__ = "announcements"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(50), nullable=False)  # COLLEGE, DEPARTMENT, EXAM, HOLIDAY, EVENT, PLACEMENT, HOSTEL, TRANSPORT, EMERGENCY
    priority = Column(String(20), default="NORMAL")  # NORMAL, HIGH, URGENT
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    link = Column(String(255), nullable=True)
    is_read = Column(Boolean, default=False, nullable=False)


# --- EVENTS & CLUBS ---

class Club(Base, TimestampMixin):
    __tablename__ = "clubs"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False)
    category = Column(String(80), nullable=False)
    description = Column(Text, nullable=False)
    coordinator_name = Column(String(150), nullable=True)


class ClubMembership(Base, TimestampMixin):
    __tablename__ = "club_memberships"
    id = Column(Integer, primary_key=True, index=True)
    club_id = Column(Integer, ForeignKey("clubs.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(30), default="PENDING")  # PENDING, APPROVED


class Event(Base, TimestampMixin):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    event_type = Column(String(80), nullable=False)  # Tech Fest, Cultural, Workshop, Hackathon, Seminar, Sports
    description = Column(Text, nullable=False)
    venue = Column(String(150), nullable=False)
    event_date = Column(String(50), nullable=False)
    capacity = Column(Integer, default=100)
    organizer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    club_id = Column(Integer, ForeignKey("clubs.id"), nullable=True)


class EventRegistration(Base, TimestampMixin):
    __tablename__ = "event_registrations"
    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    qr_token = Column(String(100), unique=True, nullable=False)
    checked_in = Column(Boolean, default=False)


# --- HOSTEL, CANTEEN, TRANSPORT, LIBRARY ---

class HostelBuilding(Base, TimestampMixin):
    __tablename__ = "hostel_buildings"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False)
    hostel_type = Column(String(30), nullable=False)  # Boys, Girls
    warden_name = Column(String(150), nullable=True)
    total_rooms = Column(Integer, default=0)


class HostelRoom(Base, TimestampMixin):
    __tablename__ = "hostel_rooms"
    id = Column(Integer, primary_key=True, index=True)
    hostel_id = Column(Integer, ForeignKey("hostel_buildings.id"), nullable=False)
    room_number = Column(String(30), nullable=False)
    capacity = Column(Integer, default=3)
    status = Column(String(30), default="AVAILABLE")


class MessMenu(Base, TimestampMixin):
    __tablename__ = "mess_menus"
    id = Column(Integer, primary_key=True, index=True)
    day_of_week = Column(String(20), nullable=False)
    breakfast = Column(Text, nullable=False)
    lunch = Column(Text, nullable=False)
    snacks = Column(Text, nullable=True)
    dinner = Column(Text, nullable=False)


class CanteenItem(Base, TimestampMixin):
    __tablename__ = "canteen_items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    category = Column(String(80), nullable=False)
    price = Column(Float, nullable=False)
    is_available = Column(Boolean, default=True)
    rating = Column(Float, default=4.0)


class TransportRoute(Base, TimestampMixin):
    __tablename__ = "transport_routes"
    id = Column(Integer, primary_key=True, index=True)
    route_number = Column(String(30), unique=True, nullable=False)
    route_name = Column(String(150), nullable=False)
    bus_number = Column(String(50), nullable=True)
    driver_name = Column(String(150), nullable=True)
    departure_time = Column(String(30), nullable=False)
    status = Column(String(30), default="ON_TIME")  # ON_TIME, DELAYED, MAINTENANCE


class TransportStop(Base, TimestampMixin):
    __tablename__ = "transport_stops"
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("transport_routes.id"), nullable=False)
    stop_name = Column(String(150), nullable=False)
    pickup_time = Column(String(30), nullable=False)
    stop_order = Column(Integer, nullable=False)


class LibraryBook(Base, TimestampMixin):
    __tablename__ = "library_books"
    id = Column(Integer, primary_key=True, index=True)
    isbn = Column(String(30), nullable=True)
    title = Column(String(250), nullable=False, index=True)
    author = Column(String(150), nullable=False)
    category = Column(String(80), nullable=False)
    total_copies = Column(Integer, default=1)
    available_copies = Column(Integer, default=1)


class BookReservation(Base, TimestampMixin):
    __tablename__ = "book_reservations"
    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("library_books.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(30), default="RESERVED")  # RESERVED, ISSUED, RETURNED, CANCELLED


# --- PLACEMENT, MARKETPLACE, BOOKINGS, FEEDBACK ---

class PlacementOpportunity(Base, TimestampMixin):
    __tablename__ = "placement_opportunities"
    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(150), nullable=False)
    role_title = Column(String(150), nullable=False)
    opportunity_type = Column(String(30), nullable=False)  # FULL_TIME, INTERNSHIP
    eligible_departments = Column(JSON, default=list)
    min_cgpa = Column(Float, nullable=True)
    package_ctc = Column(String(80), nullable=True)
    deadline = Column(String(50), nullable=False)
    description = Column(Text, nullable=False)


class MarketplaceListing(Base, TimestampMixin):
    __tablename__ = "marketplace_listings"
    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(150), nullable=False)
    category = Column(String(80), nullable=False)
    condition = Column(String(50), nullable=False)
    price = Column(Float, nullable=False)
    description = Column(Text, nullable=False)
    image_url = Column(String(500), nullable=True)
    status = Column(String(30), default="ACTIVE")  # ACTIVE, SOLD, REMOVED


class FacilityBooking(Base, TimestampMixin):
    __tablename__ = "facility_bookings"
    id = Column(Integer, primary_key=True, index=True)
    facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    requester_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    booking_date = Column(String(30), nullable=False)
    start_time = Column(String(20), nullable=False)
    end_time = Column(String(20), nullable=False)
    purpose = Column(Text, nullable=False)
    status = Column(String(30), default="PENDING")  # PENDING, APPROVED, REJECTED, CANCELLED


class Feedback(Base, TimestampMixin):
    __tablename__ = "feedback"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category = Column(String(80), nullable=False)
    subject = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    is_anonymous = Column(Boolean, default=False)
    upvotes = Column(Integer, default=0)
    status = Column(String(30), default="SUBMITTED")  # SUBMITTED, UNDER_REVIEW, PLANNED, IMPLEMENTED


class Survey(Base, TimestampMixin):
    __tablename__ = "surveys"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    questions = Column(JSON, default=list)
    is_active = Column(Boolean, default=True)


class SurveyResponse(Base, TimestampMixin):
    __tablename__ = "survey_responses"
    id = Column(Integer, primary_key=True, index=True)
    survey_id = Column(Integer, ForeignKey("surveys.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    answers = Column(JSON, default=dict)


# --- AI & AUDIT ---

class AIConversation(Base, TimestampMixin):
    __tablename__ = "ai_conversations"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    prompt = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    sources = Column(JSON, default=list)


class AIFeedback(Base, TimestampMixin):
    __tablename__ = "ai_feedback"
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("ai_conversations.id"), nullable=False)
    is_helpful = Column(Boolean, nullable=False)


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    resource_type = Column(String(80), nullable=False)
    resource_id = Column(String(50), nullable=True)
    details = Column(JSON, nullable=True)

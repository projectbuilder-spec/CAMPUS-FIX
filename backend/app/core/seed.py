from sqlalchemy.orm import Session
from app.models.models import (
    Role, User, StudentProfile, FacultyProfile, StaffProfile,
    Department, Building, Facility, ComplaintCategory, Complaint,
    Announcement, HostelBuilding, MessMenu, CanteenItem,
    TransportRoute, TransportStop, LibraryBook, PlacementOpportunity,
    Club, Event, LostItem, FoundItem
)
from app.core.security import get_password_hash


def seed_database(db: Session):
    if db.query(Role).first():
        return

    # 1. Roles
    roles = {
        "student": Role(name="student", description="JNNCE Student Portal access"),
        "faculty": Role(name="faculty", description="JNNCE Faculty Portal access"),
        "maintenance": Role(name="maintenance", description="Campus Maintenance & Support Staff"),
        "admin": Role(name="admin", description="CampusFix System & College Administrator"),
    }
    db.add_all(roles.values())
    db.flush()

    # 2. Demo Departments (Configurable by Admin)
    depts = [
        Department(code="CSE", name="Computer Science & Engineering (Demo)", hod_name="Configured by Admin"),
        Department(code="ECE", name="Electronics & Communication Engineering (Demo)", hod_name="Configured by Admin"),
        Department(code="ME", name="Mechanical Engineering (Demo)", hod_name="Configured by Admin"),
        Department(code="CE", name="Civil Engineering (Demo)", hod_name="Configured by Admin"),
        Department(code="ISE", name="Information Science & Engineering (Demo)", hod_name="Configured by Admin"),
    ]
    db.add_all(depts)
    db.flush()

    # 3. Demo Buildings (Editable Campus Map)
    buildings = [
        Building(name="Main Academic Block (Demo)", code="MAB", description="Central classrooms & admin", map_x=45.0, map_y=35.0, qr_code="JNNCE-MAB"),
        Building(name="CSE & ISE Block (Demo)", code="CSB", description="Computer Science & IS Labs", map_x=65.0, map_y=45.0, qr_code="JNNCE-CSB"),
        Building(name="Central Library (Demo)", code="LIB", description="JNNCE Central Library & Digital Hub", map_x=30.0, map_y=55.0, qr_code="JNNCE-LIB"),
        Building(name="Hostel & Mess Complex (Demo)", code="HST", description="Student residential blocks", map_x=20.0, map_y=75.0, qr_code="JNNCE-HST"),
        Building(name="Main Auditorium (Demo)", code="AUD", description="Events & Seminars", map_x=75.0, map_y=70.0, qr_code="JNNCE-AUD"),
    ]
    db.add_all(buildings)
    db.flush()

    # 4. Demo Facilities
    facilities = [
        Facility(name="Main Auditorium (Demo)", facility_type="Auditorium", building_id=buildings[4].id, capacity=500),
        Facility(name="CSE Seminar Hall (Demo)", facility_type="Seminar Hall", building_id=buildings[1].id, capacity=120),
        Facility(name="Central Conference Room (Demo)", facility_type="Conference Room", building_id=buildings[0].id, capacity=30),
    ]
    db.add_all(facilities)

    # 5. Complaint Categories
    categories = [
        ComplaintCategory(name="Infrastructure", subcategories=["Broken classroom benches", "Damaged desks", "Non-functional fans", "Non-functional lights", "Projector problems", "Damaged doors", "Ceiling problems", "Classroom cleanliness"], default_sla_hours=48),
        ComplaintCategory(name="Electrical", subcategories=["Power outages", "Electrical equipment failures", "Lighting issues", "Charging-point problems", "Wiring-related concerns"], default_sla_hours=24),
        ComplaintCategory(name="Water & Sanitation", subcategories=["Water leakage", "Drinking water problems", "Water cooler issues", "Washroom cleanliness", "Plumbing problems", "Drainage problems"], default_sla_hours=24),
        ComplaintCategory(name="Academic Facilities", subcategories=["Laboratory equipment problems", "Computer system problems", "Network issues", "Printer problems", "Library infrastructure"], default_sla_hours=48),
        ComplaintCategory(name="Hostel", subcategories=["Room maintenance", "Water availability", "Mess hygiene", "Laundry facility problems", "Wi-Fi issues"], default_sla_hours=24),
        ComplaintCategory(name="Campus", subcategories=["Parking problems", "Road damage", "Garden maintenance", "Sports equipment problems", "Canteen hygiene", "Accessibility concerns"], default_sla_hours=72),
    ]
    db.add_all(categories)

    # 6. Demo Users (Clearly marked demo accounts for local testing)
    demo_pw = get_password_hash("CampusFix@2026")
    student_user = User(email="student.demo@jnnce.ac.in", hashed_password=demo_pw, full_name="Demo Student (JNNCE)", role_id=roles["student"].id, is_verified=True, points=120)
    faculty_user = User(email="faculty.demo@jnnce.ac.in", hashed_password=demo_pw, full_name="Demo Faculty (JNNCE)", role_id=roles["faculty"].id, is_verified=True, points=80)
    staff_user = User(email="staff.demo@jnnce.ac.in", hashed_password=demo_pw, full_name="Demo Maintenance Staff", role_id=roles["maintenance"].id, is_verified=True, points=150)
    admin_user = User(email="admin.demo@jnnce.ac.in", hashed_password=demo_pw, full_name="Demo Campus Admin", role_id=roles["admin"].id, is_verified=True, points=200)
    db.add_all([student_user, faculty_user, staff_user, admin_user])
    db.flush()

    db.add(StudentProfile(user_id=student_user.id, usn="4JN23CS000-DEMO", department_id=depts[0].id, branch="CSE", semester=5, section="A", academic_year="2025-26", hostel_resident=True, transport_user=True))
    db.add(FacultyProfile(user_id=faculty_user.id, employee_id="JNNCE-FAC-DEMO", department_id=depts[0].id, designation="Assistant Professor", office_room="CSB-204"))
    db.add(StaffProfile(user_id=staff_user.id, staff_code="JNNCE-MAINT-01", specialty="Electrical & Infrastructure", assigned_building_id=buildings[0].id))

    # 7. Sample Complaints
    c1 = Complaint(
        complaint_code="CMP-JNNCE-1001",
        reporter_id=student_user.id,
        category="Electrical",
        subcategory="Non-functional fans",
        title="Ceiling fan not working in CSB-301 (Demo)",
        description="Two ceiling fans near the back row of room CSB-301 are not rotating since morning.",
        building_id=buildings[1].id,
        building_name="CSE & ISE Block (Demo)",
        floor="3rd Floor",
        room_number="CSB-301",
        department_id=depts[0].id,
        priority="HIGH",
        status="ASSIGNED",
        ai_suggested_category="Electrical",
        ai_suggested_priority="HIGH",
        ai_summary="[Electrical | HIGH] Ceiling fan not working in CSB-301",
    )
    c2 = Complaint(
        complaint_code="CMP-JNNCE-1002",
        reporter_id=student_user.id,
        category="Water & Sanitation",
        subcategory="Water cooler issues",
        title="Drinking water cooler warm in Main Block (Demo)",
        description="The water cooler on the ground floor of Main Academic Block is dispensing warm water.",
        building_id=buildings[0].id,
        building_name="Main Academic Block (Demo)",
        floor="Ground Floor",
        room_number="Corridor-G2",
        priority="MEDIUM",
        status="SUBMITTED",
        ai_suggested_category="Water & Sanitation",
        ai_suggested_priority="MEDIUM",
        ai_summary="[Water & Sanitation | MEDIUM] Drinking water cooler warm",
    )
    db.add_all([c1, c2])

    # 8. Announcements
    db.add_all([
        Announcement(title="Welcome to CampusFix JNNCE (Demo)", content="CampusFix is now live for reporting campus issues, booking facilities, and accessing campus services.", category="COLLEGE", priority="HIGH", author_id=admin_user.id),
        Announcement(title="Internal Assessment Schedule Notice (Demo)", content="Departments will publish verified IA schedules shortly. Please check Academics tab for updates.", category="EXAM", priority="NORMAL", author_id=faculty_user.id),
    ])

    # 9. Hostels (Official JNNCE Hostels)
    db.add_all([
        HostelBuilding(name="Krishna Hostel (2 Sharing)", hostel_type="Boys — 2 Sharing", warden_name="Configured by Admin", total_rooms=60),
        HostelBuilding(name="Tunga Hostel (3 Sharing)", hostel_type="Boys — 3 Sharing", warden_name="Configured by Admin", total_rooms=60),
        HostelBuilding(name="Sharavathi Hostel (1 Sharing)", hostel_type="1 Sharing", warden_name="Configured by Admin", total_rooms=50),
        HostelBuilding(name="Bhadra Hostel (Freshers 1st Year)", hostel_type="Freshers (1st Year)", warden_name="Configured by Admin", total_rooms=60),
    ])
    db.add(MessMenu(day_of_week="Monday", breakfast="Idli, Vada, Sambar, Coffee/Tea", lunch="Rice, Sambar, Rasam, Chapati, Curd", snacks="Biscuits & Tea", dinner="Chapati, Veg Curry, Rice, Dal"))
    db.add_all([
        CanteenItem(name="Masala Dosa (Demo)", category="South Indian", price=45.0, is_available=True, rating=4.5),
        CanteenItem(name="Veg Pulao (Demo)", category="Lunch", price=55.0, is_available=True, rating=4.2),
        CanteenItem(name="Filter Coffee (Demo)", category="Beverages", price=15.0, is_available=True, rating=4.7),
    ])
    r1 = TransportRoute(route_number="R-01", route_name="Shivamogga Bus Stand → JNNCE Campus (Demo)", bus_number="KA-14-DEMO-01", departure_time="08:15 AM", status="ON_TIME")
    db.add(r1)
    db.flush()
    db.add(TransportStop(route_id=r1.id, stop_name="Shivamogga KSRTC Stand (Demo)", pickup_time="08:15 AM", stop_order=1))
    db.add(TransportStop(route_id=r1.id, stop_name="Gopi Circle (Demo)", pickup_time="08:25 AM", stop_order=2))

    db.add_all([
        LibraryBook(isbn="978-0132350884", title="Clean Code (Demo)", author="Robert C. Martin", category="Computer Science", total_copies=5, available_copies=3),
        LibraryBook(isbn="978-0262033848", title="Introduction to Algorithms (Demo)", author="Cormen et al.", category="Computer Science", total_copies=4, available_copies=2),
    ])
    db.add(PlacementOpportunity(company_name="TechCorp India (Demo)", role_title="Software Engineer Intern", opportunity_type="INTERNSHIP", eligible_departments=["CSE", "ISE", "ECE"], min_cgpa=7.0, package_ctc="₹25,000/month", deadline="2026-12-30", description="Demo internship listing configured by Placement Cell."))
    club = Club(name="JNNCE Coding & AI Club", category="Technical", description="Student community for software engineering, AI, and hackathons.", coordinator_name="Faculty Coordinator")
    db.add(club)
    db.flush()
    db.add(LostItem(reporter_id=student_user.id, title="Scientific Calculator (Demo)", category="Stationery", description="Casio fx-991EX left near Library reading room.", location_lost="Central Library (Demo)", date_lost="2026-12-09"))
    db.add(FoundItem(reporter_id=staff_user.id, title="Blue Water Bottle (Demo)", category="Other personal belongings", description="Found near CSB 2nd floor corridor.", location_found="CSE & ISE Block (Demo)", date_found="2026-12-10"))

    db.commit()

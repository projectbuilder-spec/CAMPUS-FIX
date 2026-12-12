"""
Modular AI Services for CampusFix (JNNCE Shivamogga).
Uses authorized database records and announcements for RAG, complaint intelligence,
predictive maintenance, and admin natural-language analytics.
If GEMINI_API_KEY or OPENAI_API_KEY is configured, it can enhance responses;
otherwise it uses deterministic, transparent, database-grounded intelligence
and clearly states when information is unavailable.
"""
from typing import Dict, Any, List, Tuple
import httpx
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.config import settings
from app.models.models import Announcement, Complaint, Building, Department, TransportRoute, HostelBuilding, LibraryBook


CATEGORY_KEYWORDS = {
    "Electrical": ["fan", "light", "power", "outage", "switch", "wiring", "charging", "socket", "bulb", "ac"],
    "Water & Sanitation": ["water", "leak", "leakage", "cooler", "washroom", "toilet", "plumbing", "drain", "pipe", "sanitation"],
    "Infrastructure": ["bench", "desk", "door", "window", "ceiling", "wall", "chair", "clean", "dust", "broken"],
    "Academic Facilities": ["projector", "smartboard", "lab", "computer", "pc", "network", "wifi", "printer", "seminar"],
    "Hostel": ["hostel", "mess", "laundry", "warden", "room"],
    "Campus": ["parking", "road", "garden", "sports", "canteen", "garbage", "waste", "accessibility"],
}

URGENCY_KEYWORDS = {
    "CRITICAL": ["fire", "spark", "short circuit", "shock", "unsafe", "emergency", "flood", "collapse"],
    "HIGH": ["broken", "outage", "no water", "leakage", "urgent", "not working", "failed"],
    "LOW": ["paint", "minor", "suggestion", "dust"],
}


def analyze_complaint_text(title: str, description: str, existing_complaints: List[Complaint]) -> Dict[str, Any]:
    text = f"{title} {description}".lower()

    # 1. Category suggestion
    suggested_category = "Infrastructure"
    best_hits = 0
    for cat, words in CATEGORY_KEYWORDS.items():
        hits = sum(1 for w in words if w in text)
        if hits > best_hits:
            best_hits = hits
            suggested_category = cat

    # 2. Priority suggestion
    suggested_priority = "MEDIUM"
    for prio, words in URGENCY_KEYWORDS.items():
        if any(w in text for w in words):
            suggested_priority = prio
            break

    # 3. Duplicate / similar detection (Jaccard word overlap)
    words_new = set(w for w in text.split() if len(w) > 3)
    similar_ids = []
    for c in existing_complaints:
        c_words = set(w for w in f"{c.title} {c.description}".lower().split() if len(w) > 3)
        if words_new and c_words:
            overlap = len(words_new & c_words) / len(words_new | c_words)
            if overlap >= 0.35:
                similar_ids.append(c.complaint_code)

    summary = f"[{suggested_category} | {suggested_priority}] {title.strip()}"
    return {
        "ai_suggested_category": suggested_category,
        "ai_suggested_priority": suggested_priority,
        "ai_summary": summary,
        "similar_complaints": similar_ids[:5],
        "note": "AI predictions are suggestions; final verification rests with authorized personnel.",
    }


def analyze_issue_image_stub(filename: str) -> Dict[str, Any]:
    """
    Modular Computer Vision interface.
    In production, wire to Gemini Vision or YOLOv8 endpoint.
    Returns structured suggestions with confidence scores.
    """
    lower = filename.lower()
    if "water" in lower or "leak" in lower:
        tags = [{"label": "Visible water leakage", "confidence": 0.84}]
    elif "bench" in lower or "desk" in lower or "chair" in lower:
        tags = [{"label": "Damaged furniture", "confidence": 0.81}]
    elif "waste" in lower or "trash" in lower:
        tags = [{"label": "Waste accumulation", "confidence": 0.79}]
    else:
        tags = [{"label": "Infrastructure issue detected", "confidence": 0.72}]

    return {
        "predictions": tags,
        "disclaimer": "Computer vision predictions are suggestions, not verified facts.",
    }


def campus_rag_chat(prompt: str, db: Session) -> Tuple[str, List[str]]:
    """
    Retrieval-Augmented Generation (RAG) grounded strictly in authorized JNNCE database records.
    """
    q = prompt.lower()
    sources: List[str] = []
    snippets: List[str] = []

    if any(k in q for k in ["announcement", "notice", "exam", "holiday", "circular"]):
        anns = db.query(Announcement).filter(Announcement.is_deleted == False).order_by(Announcement.created_at.desc()).limit(3).all()
        if anns:
            sources.append("College Announcements")
            for a in anns:
                snippets.append(f"- **{a.title}** ({a.category}): {a.content[:180]}")

    if any(k in q for k in ["jnnce", "college", "established", "naac", "vtu", "aicte", "nes", "contact", "phone", "address", "email", "library", "idea lab", "techzone", "janvey", "intake", "course", "ug", "pg", "mba", "mca", "alumni"]):
        sources.append("JNNCE Official College Profile")
        snippets.append(
            "JNNCE (Jawaharlal Nehru New College of Engineering), Navule, Shivamogga – 577204, Karnataka. "
            "Est. 1980 by National Education Society (NES). Affiliated to VTU Belagavi, AICTE approved, NAAC A Grade, ~39 acres, 20,000+ alumni. "
            "Contacts: Phone 08182-268800 | Principal Office 08182-225341 | Email principal@jnnce.ac.in | Website jnnce.ac.in.\n"
            "UG Intakes: CSE (240), ISE (180), ECE (120), AIML (120), Civil (60), Mechanical (60), EEE (60), ETE (60), CSE Data Science (60), Robotics & AI (60). PG: MBA, MCA.\n"
            "Library: 2,049.03 sq.m, Lending 9:30 AM–5:30 PM, Reference 8 AM–8 PM (9:30 PM during exams), e-Lib automation.\n"
            "Research & Innovation: JNNRIC, AICTE Idea Lab, VTU Skill Lab, JNNCART, NAIN, VTU Consortium.\n"
            "Fests: Techzone (Technical), JANVEY (Sports & Cultural)."
        )

    if any(k in q for k in ["principal", "dean", "hod", "head", "department", "faculty", "vijaya", "sathyanarayana", "civil", "mechanical", "cse", "ise", "ece", "eee", "aiml", "robotics", "data science", "mba", "mca"]):
        sources.append("JNNCE Key Functionaries & Departments")
        snippets.append(
            "JNNCE Administration: Principal: Dr. Y. Vijaya Kumar | Dean (Research & Development): Dr. Sathyanarayana S. V.\n"
            "Department Heads (HODs): Civil: Dr. Karthika B. S. | Mechanical: Dr. Amith Kumar S. J. | "
            "EEE: Dr. H. B. Suresh | ECE: Dr. Pramod Kumar S. | CSE: Dr. Jalesh Kumar | ISE: Dr. Raghavendra R. J. | "
            "ETE: Dr. S. Surendra | AIML: Dr. Chetan K. R. | Robotics & AI: Dr. Basappaji K. M. | "
            "CSE – Data Science: Dr. Manjula G. R. | MBA: Dr. C. Srikanth | MCA: Dr. Hemanth Kumar."
        )

    if any(k in q for k in ["bus", "transport", "route", "pickup", "timing", "supervisor", "praveen", "bhadravathi", "shivamogga"]):
        sources.append("JNNCE Transport Department (2026-27)")
        snippets.append(
            "JNNCE Transport Contacts: Supervisor Praveen Kumar (7019906292), Maintenance Neelakanta M E (92439 92119), "
            "Chairman Rabinandan J (chairman_transport@jnnce.ac.in).\n"
            "Morning Pickups: Bhadravathi 07:15 AM / Shivamogga 07:45 AM (for 08:25 AM Class); "
            "Bhadravathi 09:10 AM / Shivamogga 10:00 AM (for 10:45 AM Class); Shivamogga 02:05 PM (for 02:30 PM Class).\n"
            "Campus Departures (Mon-Fri): Shivamogga 12:45 PM, 01:45 PM & 05:30 PM; Bhadravathi 01:45 PM & 05:40 PM.\n"
            "Routes: Sahyadri College, Marigaddige, Gopala Gowda Ext, Tempo Stand, Gopala, Girls Hostel, Ragigudda Circle, "
            "Sahyadri Colony, Karnataka Sangha, Bommanakatte (8:25 AM only), Shakthi Dhama, Bhadravathi."
        )

    if any(k in q for k in ["hostel", "mess", "warden"]):
        hostels = db.query(HostelBuilding).filter(HostelBuilding.is_deleted == False).all()
        if hostels:
            sources.append("Hostel Directory")
            for h in hostels:
                snippets.append(f"- {h.name} ({h.hostel_type} Hostel) — {h.total_rooms} rooms")

    if any(k in q for k in ["library", "book"]):
        books = db.query(LibraryBook).filter(LibraryBook.is_deleted == False).limit(3).all()
        if books:
            sources.append("Library Catalogue")
            for b in books:
                snippets.append(f"- *{b.title}* by {b.author} ({b.available_copies}/{b.total_copies} available)")

    if any(k in q for k in ["complaint", "report", "issue", "status"]):
        sources.append("Complaint Workflow")
        snippets.append(
            "You can report issues under **Report Issue** in the Student Portal. "
            "Lifecycle: SUBMITTED → UNDER REVIEW → VERIFIED → ASSIGNED → IN PROGRESS → RESOLVED → CLOSED."
        )

    if not snippets:
        base_context = "No specific matching records found in local database."
    else:
        base_context = "\n".join(snippets)

    # If Gemini API key is configured, use gemini-2.5-flash grounded in JNNCE context
    if settings.GEMINI_API_KEY:
        try:
            resp = httpx.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={settings.GEMINI_API_KEY}",
                headers={"Content-Type": "application/json"},
                json={
                    "contents": [
                        {
                            "parts": [
                                {
                                    "text": (
                                        "You are CampusFix AI, a deeply analytical, broad-thinking AI mentor, coding expert, and placement coach for JNNCE Shivamogga. "
                                        "Think step-by-step and provide comprehensive, structured, practical answers. "
                                        "You can: (1) answer any JNNCE campus question, (2) guide JNNCE students on placements, DSA, resumes, and interviews, "
                                        "(3) teach programming, write/debug production code, and teach high-demand tech skills (AI/ML, Full-Stack, Cloud, DevOps, System Design). "
                                        f"When relevant, use this JNNCE Campus Context:\n{base_context}\n\nQuestion: {prompt}"
                                    )
                                }
                            ]
                        }
                    ]
                    "generationConfig": {
                        "maxOutputTokens": 8192,
                        "temperature": 0.3,
                        "thinkingConfig": {"thinkingBudget": 4096},
                    },
                },
                timeout=30.0,
            )
            resp.raise_for_status()
            data = resp.json()
            ai_text = data["candidates"][0]["content"]["parts"][0]["text"]
            return ai_text, sources + ["Google Gemini (gemini-3.5-flash-lite)"]
        except Exception:
            pass

    # If OpenAI (ChatGPT) API key is configured, use gpt-4o-mini grounded in JNNCE context
    if settings.OPENAI_API_KEY:
        try:
            resp = httpx.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "gpt-4o-mini",
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                "You are CampusFix AI, an intelligent assistant for JNNCE Shivamogga students and faculty. "
                                "You can answer any general, academic, coding, or campus question like ChatGPT. "
                                "When relevant, use the JNNCE campus context provided below."
                            ),
                        },
                        {"role": "user", "content": f"JNNCE Campus Context:\n{base_context}\n\nQuestion: {prompt}"},
                    ],
                    "temperature": 0.2,
                    "generationConfig": {
                        "maxOutputTokens": 8192,
                        "temperature": 0.3,
                        "thinkingConfig": {"thinkingBudget": 4096},
                    },
                },
                timeout=30.0,
            )
            resp.raise_for_status()
            data = resp.json()
            ai_text = data["choices"][0]["message"]["content"]
            return ai_text, sources + ["OpenAI ChatGPT (gpt-4o-mini)"]
        except Exception:
            pass

    if not snippets:
        return (
            "I don't have verified information on that specific query in the current JNNCE CampusFix records. "
            "Please check with the respective JNNCE department or administration office, or ask about announcements, "
            "transport routes, hostels, library books, or complaint procedures.",
            [],
        )

    reply = "Here is what I found in authorized CampusFix JNNCE records:\n\n" + base_context
    return reply, sources


def admin_nl_query(prompt: str, db: Session) -> Dict[str, Any]:
    q = prompt.lower()
    total = db.query(Complaint).filter(Complaint.is_deleted == False).count()
    pending = db.query(Complaint).filter(Complaint.is_deleted == False, Complaint.status.notin_(["RESOLVED", "CLOSED"])).count()

    if "building" in q:
        rows = (
            db.query(Complaint.building_name, func.count(Complaint.id))
            .filter(Complaint.is_deleted == False)
            .group_by(Complaint.building_name)
            .order_by(func.count(Complaint.id).desc())
            .limit(5)
            .all()
        )
        answer = "Top buildings by complaint volume: " + (", ".join(f"{b or 'Unspecified'}: {c}" for b, c in rows) or "No data yet.")
    elif "category" in q or "frequent" in q or "repeated" in q:
        rows = (
            db.query(Complaint.category, func.count(Complaint.id))
            .filter(Complaint.is_deleted == False)
            .group_by(Complaint.category)
            .order_by(func.count(Complaint.id).desc())
            .limit(5)
            .all()
        )
        answer = "Most frequently reported categories: " + (", ".join(f"{cat}: {c}" for cat, c in rows) or "No data yet.")
    else:
        answer = f"CampusFix currently tracks {total} total complaints, with {pending} active/pending resolution."

    return {"query": prompt, "answer": answer, "total_complaints": total, "pending_complaints": pending}

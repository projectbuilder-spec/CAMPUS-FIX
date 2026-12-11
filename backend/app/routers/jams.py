import httpx
from fastapi import APIRouter, Depends, HTTPException
from app.core.config import settings
from app.core.security import get_current_user
from app.models.models import User

router = APIRouter(prefix="/api/jams", tags=["JNNCE JAMS Integration"])


@router.get("/status")
def jams_status(current_user: User = Depends(get_current_user)):
    configured = bool(settings.JAMS_BASE_URL and settings.JAMS_API_KEY)
    return {
        "configured": configured,
        "base_url": settings.JAMS_BASE_URL or None,
        "message": (
            "JNNCE JAMS API is configured and ready."
            if configured
            else "Awaiting administrator configuration: set JAMS_BASE_URL and JAMS_API_KEY in backend .env."
        ),
    }


@router.get("/student-summary")
async def get_jams_student_summary(current_user: User = Depends(get_current_user)):
    if not settings.JAMS_BASE_URL or not settings.JAMS_API_KEY:
        return {
            "connected": False,
            "message": "JAMS API credentials not configured. Contact JNNCE CampusFix Admin.",
            "usn": current_user.student_profile.usn if current_user.student_profile else None,
        }

    usn = current_user.student_profile.usn if current_user.student_profile else None
    if not usn:
        raise HTTPException(status_code=400, detail="No USN linked to this account")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                f"{settings.JAMS_BASE_URL.rstrip('/')}/students/{usn}/summary",
                headers={"Authorization": f"Bearer {settings.JAMS_API_KEY}"},
            )
            resp.raise_for_status()
            return {"connected": True, "data": resp.json()}
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Failed to reach JNNCE JAMS API: {str(exc)}")

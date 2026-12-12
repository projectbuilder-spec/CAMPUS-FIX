import random
import smtplib
from email.message import EmailMessage
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr, Field
from app.core.config import settings
from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token, get_current_user
from app.models.models import User, Role, StudentProfile, AuditLog
from app.schemas.schemas import UserRegister, UserLogin, Token, UserOut

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

# In-memory OTP store: {email: {"code": "123456", "expires": datetime}}
RESET_CODES: dict = {}


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    code: str = Field(min_length=6, max_length=6)
    new_password: str = Field(min_length=6)


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    role = db.query(Role).filter(Role.name == payload.role.lower()).first()
    if not role:
        role = db.query(Role).filter(Role.name == "student").first()

    user = User(
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name,
        role_id=role.id,
        is_active=True,
        is_verified=payload.email.endswith("@jnnce.ac.in"),
    )
    db.add(user)
    db.flush()

    if role.name == "student" and payload.usn:
        db.add(StudentProfile(
            user_id=user.id,
            usn=payload.usn,
            department_id=payload.department_id,
            semester=payload.semester,
            section=payload.section,
        ))

    db.add(AuditLog(user_id=user.id, action="USER_REGISTERED", resource_type="user", resource_id=str(user.id)))
    db.commit()
    db.refresh(user)

    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role_name=role.name,
        is_active=user.is_active,
        is_verified=user.is_verified,
        points=user.points,
        avatar_url=user.avatar_url,
    )


@router.post("/login", response_model=Token)
def login(payload: UserLogin, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email, User.is_deleted == False).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    client_ip = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or (request.client.host if request.client else "unknown")
    token = create_access_token(data={"sub": str(user.id), "role": user.role.name})
    db.add(AuditLog(
        user_id=user.id,
        action="USER_LOGIN",
        resource_type="user",
        resource_id=str(user.id),
        details={"ip_address": client_ip},
    ))
    db.commit()
    return Token(access_token=token)


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role_name=current_user.role.name,
        is_active=current_user.is_active,
        is_verified=current_user.is_verified,
        points=current_user.points,
        avatar_url=current_user.avatar_url,
    )


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email, User.is_deleted == False).first()
    if not user:
        raise HTTPException(status_code=404, detail="No account found with that email")

    code = f"{random.randint(100000, 999999)}"
    RESET_CODES[payload.email] = {
        "code": code,
        "expires": datetime.now(timezone.utc) + timedelta(minutes=15),
    }

    if settings.SMTP_EMAIL and settings.SMTP_PASSWORD:
        try:
            msg = EmailMessage()
            msg["Subject"] = "CampusFix Password Reset Code"
            msg["From"] = settings.SMTP_EMAIL
            msg["To"] = payload.email
            msg.set_content(f"Your CampusFix password reset code is: {code}\n\nThis code expires in 15 minutes.")
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=10) as smtp:
                smtp.starttls()
                smtp.login(settings.SMTP_EMAIL, settings.SMTP_PASSWORD)
                smtp.send_message(msg)
            return {"message": "Verification code sent to your Gmail."}
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Failed to send email: {str(exc)}")

    return {
        "message": "Verification code generated (configure SMTP_EMAIL & SMTP_PASSWORD in .env for live Gmail delivery).",
        "dev_code": code,
    }


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    entry = RESET_CODES.get(payload.email)
    if not entry or entry["code"] != payload.code or datetime.now(timezone.utc) > entry["expires"]:
        raise HTTPException(status_code=400, detail="Invalid or expired verification code")

    user = db.query(User).filter(User.email == payload.email, User.is_deleted == False).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.hashed_password = get_password_hash(payload.new_password)
    db.commit()
    RESET_CODES.pop(payload.email, None)
    return {"message": "Password updated successfully. You can now sign in."}

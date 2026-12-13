"""
AI Money Machine OS (AMMOS) - Auth API Controller
Version: 3.0 (First Setup Wizard, RBAC & Production Security)
Exposes authentication endpoints (/setup-status, /setup, /login, /verify, /verify-pin, /logout, /me)
"""

from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, status, Header, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.identity_service import IdentityService
from backend.middleware.authentication import get_current_user_context

auth_router = APIRouter(prefix="/auth", tags=["Auth & First Setup"])


class SetupWizardRequest(BaseModel):
    ceo_name: str
    company_name: str
    email: str
    password: str
    recovery_email: Optional[str] = None
    timezone: Optional[str] = "UTC"
    currency: Optional[str] = "USD"
    country: Optional[str] = "US"
    language: Optional[str] = "en"
    bootstrap_token: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str
    remember_me: Optional[bool] = False


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    expires_at: str
    user: dict


class VerifyPinRequest(BaseModel):
    pin_or_password: str


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    company: Optional[str] = None
    timezone: Optional[str] = None
    currency: Optional[str] = None
    language: Optional[str] = None
    profile_photo: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


class CreateUserRequest(BaseModel):
    email: str
    password: str
    full_name: str
    role: str = "EMPLOYEE"
    company: Optional[str] = None
    timezone: Optional[str] = None


class ToggleUserStatusRequest(BaseModel):
    target_email: str
    is_active: bool


class CEOPasswordRecoveryRequest(BaseModel):
    email: str
    reset_token: str
    new_password: str


@auth_router.get("/setup-status", summary="Check if First Setup Wizard completed")
async def get_setup_status(db: AsyncSession = Depends(get_db)):
    """Returns status of system initialization."""
    service = IdentityService(db)
    initialized = await service.is_system_initialized_async()
    return {"initialized": initialized}


@auth_router.post("/setup", response_model=LoginResponse, summary="Execute First Setup Wizard")
async def execute_setup(body: SetupWizardRequest, db: AsyncSession = Depends(get_db)):
    """Create encrypted CEO account during First Run Experience (locked once initialized)."""
    service = IdentityService(db)
    result = await service.create_first_ceo_account_async(body.model_dump())
    return result


@auth_router.post("/login", response_model=LoginResponse, summary="User / Agent Login")
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Authenticate user credentials against PBKDF2 hashed store and return JWT bearer token."""
    service = IdentityService(db)
    result = await service.authenticate_user(
        email=body.email, password_plain=body.password, remember_me=body.remember_me or False
    )
    return result


@auth_router.get("/me", summary="Get Current User Session Context")
async def get_me(
    user_ctx: dict = Depends(get_current_user_context),
    db: AsyncSession = Depends(get_db),
):
    """Get active session context (sanitized in public demo mode)."""
    if user_ctx.get("is_demo_session"):
        return {
            "id": "demo-viewer",
            "email": "demo@ammos.local",
            "full_name": "AMMOS Demo Viewer",
            "role": "DEMO_ACCESS",
            "is_superuser": False,
            "is_demo_session": True,
        }
    service = IdentityService(db)
    return await service.get_me_async(user_ctx)


@auth_router.post("/profile", summary="Update User Profile (Role is read-only)")
async def update_profile(
    body: ProfileUpdateRequest,
    user_ctx: dict = Depends(get_current_user_context),
    db: AsyncSession = Depends(get_db),
):
    """Update profile settings for authenticated user (disabled in public demo mode)."""
    if user_ctx.get("is_demo_session"):
        raise HTTPException(status_code=403, detail="Authenticated session required; profile updates are disabled in demo mode.")
    service = IdentityService(db)
    res = await service.update_profile_async(user_ctx.get("email"), body.model_dump(exclude_unset=True))
    return res


@auth_router.post("/change-password", summary="Change Current User Password")
async def change_password(
    body: ChangePasswordRequest,
    user_ctx: dict = Depends(get_current_user_context),
    db: AsyncSession = Depends(get_db),
):
    """Change user password requiring current password verification (disabled in public demo mode)."""
    if user_ctx.get("is_demo_session"):
        raise HTTPException(status_code=403, detail="Authenticated session required; password changes are disabled in demo mode.")
    service = IdentityService(db)
    res = await service.change_password_async(user_ctx.get("email"), body.current_password, body.new_password)
    return res


@auth_router.post("/recover-ceo-password", summary="Recover CEO Password via One-Time Environment Reset Token")
async def recover_ceo_password(
    body: CEOPasswordRecoveryRequest,
    db: AsyncSession = Depends(get_db),
):
    """Verify one-time CEO_PASSWORD_RESET_TOKEN, reset CEO users.password_hash in SQL DB, and sync identity store."""
    service = IdentityService(db)
    res = await service.recover_ceo_password_async(
        email=body.email,
        reset_token=body.reset_token,
        new_password=body.new_password,
    )
    return res


@auth_router.get("/users", summary="List Registered Users (CEO / Admin)")
async def list_users(
    user_ctx: dict = Depends(get_current_user_context),
    db: AsyncSession = Depends(get_db),
):
    """List all registered users in the organization."""
    if user_ctx.get("is_demo_session"):
        raise HTTPException(status_code=403, detail="Authenticated CEO/Admin role required.")
    service = IdentityService(db)
    res = await service.list_users_async(user_ctx.get("role", ""))
    return res


@auth_router.post("/users/create", summary="Create New User Account (CEO only)")
async def create_user(
    body: CreateUserRequest,
    user_ctx: dict = Depends(get_current_user_context),
    db: AsyncSession = Depends(get_db),
):
    """Create new Admin, Manager, Employee, or Viewer account."""
    if user_ctx.get("is_demo_session"):
        raise HTTPException(status_code=403, detail="Authenticated CEO role required.")
    service = IdentityService(db)
    res = await service.create_user_async(user_ctx.get("role", ""), body.model_dump())
    return res


@auth_router.post("/users/status", summary="Enable / Disable User Account (CEO only)")
async def toggle_user_status(
    body: ToggleUserStatusRequest,
    user_ctx: dict = Depends(get_current_user_context),
    db: AsyncSession = Depends(get_db),
):
    """Toggle user active status."""
    if user_ctx.get("is_demo_session"):
        raise HTTPException(status_code=403, detail="Authenticated CEO role required.")
    service = IdentityService(db)
    res = await service.set_user_status_async(user_ctx.get("role", ""), body.target_email, body.is_active)
    return res


@auth_router.post("/verify-pin", summary="Verify CEO Step-Up Authorization PIN/Password")
async def verify_ceo_pin(
    body: VerifyPinRequest,
    user_ctx: dict = Depends(get_current_user_context),
    db: AsyncSession = Depends(get_db),
):
    """Validate CEO PIN/Password against authenticated CEO's stored PBKDF2 hash."""
    if user_ctx.get("is_demo_session") or (str(user_ctx.get("role", "")).upper() != "CEO" and not user_ctx.get("is_superuser")):
        raise HTTPException(status_code=403, detail="CEO role required for step-up verification.")
    service = IdentityService(db)
    valid = await service.verify_ceo_pin(body.pin_or_password, email=user_ctx.get("email"))
    if not valid:
        raise HTTPException(status_code=403, detail="Invalid CEO security PIN or password.")
    return {"status": "SUCCESS", "authenticated": True, "scope": "CEO_STEP_UP_UNLOCKED"}


@auth_router.post("/logout", summary="Logout Active User Session")
async def logout(user_ctx: dict = Depends(get_current_user_context)):
    """Clear session audit record for authenticated user."""
    return {"status": "SUCCESS", "message": "Logged out successfully.", "email": user_ctx.get("email")}


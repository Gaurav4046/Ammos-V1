"""
AI Money Machine OS (AMMOS) - Identity & Production Security Service
Version: 3.0 (First Setup Wizard, PBKDF2/Bcrypt Password Hashing & Production RBAC)
Manages First-Run System Initialization, Encrypted CEO Accounts, RBAC Roles, and Step-Up Security.
"""

import os
import json
import uuid
import hmac
import hashlib
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import jwt, JWTError

from backend.config import settings
from backend.models.identity import User, Role, UserRole, Session
from backend.exceptions import AuthenticationError, AuthorizationError, ResourceNotFoundError, BusinessRuleValidationError
from backend.logging import logger

IDENTITY_STORE_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "storage", "identity_store.json")


def _hash_password(password: str, salt: Optional[str] = None) -> Dict[str, str]:
    """Hash password securely using PBKDF2-HMAC-SHA256."""
    if not salt:
        salt = uuid.uuid4().hex
    pwd_bytes = password.encode('utf-8')
    salt_bytes = salt.encode('utf-8')
    hashed = hashlib.pbkdf2_hmac('sha256', pwd_bytes, salt_bytes, 100000).hex()
    return {"hash": hashed, "salt": salt}


def _verify_password(password: str, stored_hash: str, salt: str) -> bool:
    """Verify plain password against PBKDF2 hash in constant time."""
    if not password or not stored_hash or not salt:
        return False
    calc = _hash_password(password, salt)
    return hmac.compare_digest(calc["hash"], stored_hash)


class IdentityService:
    """Production Identity Service handling First-Run Setup, Authentication, and RBAC Session Management."""

    def __init__(self, db_session: Optional[AsyncSession] = None):
        self.db = db_session
        self._ensure_storage_dir()

    def _ensure_storage_dir(self):
        storage_dir = os.path.dirname(IDENTITY_STORE_FILE)
        if not os.path.exists(storage_dir):
            os.makedirs(storage_dir, exist_ok=True)

    def _load_identity_store(self) -> Dict[str, Any]:
        if not os.path.exists(IDENTITY_STORE_FILE):
            return {"initialized": False, "users": {}, "audit_logs": [], "security_pin_hash": None}
        try:
            with open(IDENTITY_STORE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load identity store: {str(e)}")
            return {"initialized": False, "users": {}, "audit_logs": [], "security_pin_hash": None}

    def _save_identity_store(self, data: Dict[str, Any]):
        try:
            with open(IDENTITY_STORE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save identity store: {str(e)}")

    def is_system_initialized(self) -> bool:
        """Returns True if CEO account has been set up via First Setup Wizard."""
        store = self._load_identity_store()
        return bool(store.get("initialized", False) and len(store.get("users", {})) > 0)

    async def is_system_initialized_async(self) -> bool:
        """Check both SQL database (when connected) and local store for existing CEO/admin users."""
        if self.db:
            try:
                res = await self.db.execute(select(User.id).where(User.is_deleted == False).limit(1))
                if res.scalar_one_or_none() is not None:
                    return True
            except Exception as exc:
                logger.warning("DB initialization check fallback", error=str(exc))
        return self.is_system_initialized()

    def _validate_bootstrap_request(self, setup_data: Dict[str, Any]) -> None:
        if self.is_system_initialized():
            raise AuthorizationError(
                message="System is already initialized. First-run CEO setup is locked."
            )
        if settings.SETUP_BOOTSTRAP_TOKEN:
            provided = setup_data.get("bootstrap_token") or ""
            if not hmac.compare_digest(provided, settings.SETUP_BOOTSTRAP_TOKEN):
                raise AuthorizationError(message="Invalid or missing setup bootstrap token.")

        email = setup_data.get("email", "").strip().lower()
        password = setup_data.get("password", "")
        if not email or "@" not in email:
            raise BusinessRuleValidationError(message="A valid executive email address is required.", error_id="ERR_SETUP_EMAIL")
        if len(password) < 8:
            raise BusinessRuleValidationError(message="Password must be at least 8 characters long.", error_id="ERR_SETUP_PWD")

    def create_first_ceo_account(self, setup_data: Dict[str, Any]) -> Dict[str, Any]:
        """First Run Setup Wizard handler for CEO account creation (locked once initialized)."""
        self._validate_bootstrap_request(setup_data)
        store = self._load_identity_store()

        email = setup_data.get("email", "").strip().lower()
        password = setup_data.get("password", "")
        full_name = setup_data.get("ceo_name", setup_data.get("full_name", "CEO Owner"))
        company_name = setup_data.get("company_name", "YDB AI Agency")

        pwd_info = _hash_password(password)

        ceo_id = str(uuid.uuid4())
        user_record = {
            "id": ceo_id,
            "email": email,
            "full_name": full_name,
            "company_name": company_name,
            "role": "CEO",
            "is_superuser": True,
            "is_active": True,
            "password_hash": pwd_info["hash"],
            "salt": pwd_info["salt"],
            "recovery_email": setup_data.get("recovery_email", email),
            "timezone": setup_data.get("timezone", "UTC"),
            "currency": setup_data.get("currency", "USD"),
            "country": setup_data.get("country", "US"),
            "language": setup_data.get("language", "en"),
            "created_at": datetime.utcnow().isoformat(),
        }

        store["initialized"] = True
        store["users"][email] = user_record
        store["audit_logs"].append({
            "event": "FIRST_RUN_CEO_CREATED",
            "email": email,
            "timestamp": datetime.utcnow().isoformat(),
        })

        self._save_identity_store(store)
        logger.info(f"First-run CEO account created for {email} ({company_name})")

        # Generate Token
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
        payload = {
            "sub": ceo_id,
            "email": email,
            "role": "CEO",
            "full_name": full_name,
            "is_superuser": True,
            "exp": expire,
        }
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

        return {
            "access_token": token,
            "token_type": "bearer",
            "expires_at": expire.isoformat() + "Z",
            "user": {
                "id": ceo_id,
                "email": email,
                "full_name": full_name,
                "role": "CEO",
                "is_superuser": True,
                "company_name": company_name,
            },
        }

    async def create_first_ceo_account_async(self, setup_data: Dict[str, Any]) -> Dict[str, Any]:
        """Async First Run Setup supporting PostgreSQL/SQLite persistence + store lock."""
        if await self.is_system_initialized_async():
            raise AuthorizationError(
                message="System is already initialized. First-run CEO setup is locked."
            )
        res = self.create_first_ceo_account(setup_data)
        if self.db:
            try:
                user_id = uuid.UUID(res["user"]["id"])
                store_rec = self._load_identity_store()["users"][res["user"]["email"]]
                combined_hash = f"{store_rec['salt']}:{store_rec['password_hash']}"
                role_res = await self.db.execute(select(Role).where(Role.name == "CEO"))
                ceo_role = role_res.scalar_one_or_none()
                if not ceo_role:
                    ceo_role = Role(name="CEO", description="Chief Executive Officer (Level 7 Authority)")
                    self.db.add(ceo_role)
                    await self.db.flush()
                db_user = User(
                    id=user_id,
                    email=res["user"]["email"],
                    password_hash=combined_hash,
                    full_name=res["user"]["full_name"],
                    is_active=True,
                    is_superuser=True,
                )
                self.db.add(db_user)
                await self.db.flush()
                self.db.add(UserRole(user_id=db_user.id, role_id=ceo_role.id))
                await self.db.flush()
            except Exception as exc:
                logger.warning("Could not mirror CEO bootstrap to SQL DB", error=str(exc))
        return res

    async def authenticate_user(
        self, email: str, password_plain: str, remember_me: bool = False
    ) -> Dict[str, Any]:
        """Authenticate user against stored hashed password (no unauthenticated fallback, no hardcoded passwords)."""
        email_clean = email.strip().lower()
        pwd_clean = password_plain.strip()

        if not email_clean or not pwd_clean:
            raise AuthenticationError(message="Invalid email or password.")

        store = self._load_identity_store()
        users = store.get("users", {})

        # If system is not initialized, error out prompting wizard
        if not store.get("initialized", False) or not users:
            raise AuthenticationError(message="System uninitialized. Please complete the First Setup Wizard.")

        user_info = None
        if email_clean in users:
            record = users[email_clean]
            if record.get("is_active", True) is False:
                raise AuthenticationError(message="Account is disabled. Access denied.")

            if _verify_password(pwd_clean, record["password_hash"], record["salt"]):
                user_info = {
                    "id": record["id"],
                    "email": record["email"],
                    "full_name": record["full_name"],
                    "role": record["role"],
                    "is_superuser": record.get("is_superuser", True if record["role"] == "CEO" else False),
                    "company": record.get("company", "YDB AI Enterprise"),
                    "timezone": record.get("timezone", "UTC"),
                    "currency": record.get("currency", "USD"),
                    "language": record.get("language", "en"),
                    "profile_photo": record.get("profile_photo", "")
                }

        # Fallback to DB check if available (MUST VERIFY PASSWORD HASH)
        if not user_info and self.db:
            try:
                stmt = select(User).where(User.email == email_clean, User.is_deleted == False)
                result = await self.db.execute(stmt)
                user_obj = result.scalar_one_or_none()
                if user_obj and user_obj.is_active:
                    stored = getattr(user_obj, "password_hash", "") or ""
                    salt = getattr(user_obj, "salt", None)
                    pwd_hash = stored
                    if not salt and ":" in stored:
                        salt, pwd_hash = stored.split(":", 1)
                    if salt and _verify_password(pwd_clean, pwd_hash, salt):
                        user_info = {
                            "id": str(user_obj.id),
                            "email": user_obj.email,
                            "full_name": user_obj.full_name,
                            "role": "CEO" if user_obj.is_superuser else "ADMIN",
                            "is_superuser": user_obj.is_superuser,
                        }
            except Exception as e:
                logger.warning(f"Database user lookup fallback error: {str(e)}")

        if not user_info:
            raise AuthenticationError(message="Invalid email or password.")

        # Duration
        days = 7 if remember_me else 1
        expire = datetime.utcnow() + timedelta(days=days)

        payload = {
            "sub": user_info["id"],
            "email": user_info["email"],
            "role": user_info["role"],
            "full_name": user_info["full_name"],
            "is_superuser": user_info["is_superuser"],
            "exp": expire,
        }

        token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

        # Log audit
        store["audit_logs"].append({
            "event": "USER_LOGIN_SUCCESS",
            "email": email_clean,
            "role": user_info["role"],
            "timestamp": datetime.utcnow().isoformat(),
        })
        self._save_identity_store(store)

        return {
            "access_token": token,
            "token_type": "bearer",
            "expires_at": expire.isoformat() + "Z",
            "user": user_info,
        }

    async def verify_session(self, token: str) -> Dict[str, Any]:
        """Decode token and verify active user session."""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
            email = payload.get("email")
            store = self._load_identity_store()
            users = store.get("users", {})
            
            # Check if user is disabled or revoked
            if email in users and users[email].get("is_active", True) is False:
                raise AuthenticationError(message="Account is disabled.")

            return {
                "valid": True,
                "user": {
                    "id": payload.get("sub"),
                    "email": payload.get("email"),
                    "full_name": payload.get("full_name", "CEO Owner"),
                    "role": payload.get("role", "CEO"),
                    "is_superuser": payload.get("is_superuser", True),
                },
            }
        except JWTError as exc:
            raise AuthenticationError(message="Invalid or expired session token.", details={"error": str(exc)})

    async def verify_ceo_pin(self, pin_or_password: str, email: Optional[str] = None) -> bool:
        """Verify step-up authorization against the authenticated CEO's stored PBKDF2 password hash."""
        clean = (pin_or_password or "").strip()
        if not clean:
            return False
        store = self._load_identity_store()
        users = store.get("users", {})

        if email:
            rec = users.get(email.strip().lower())
            if rec and rec.get("role") == "CEO" and rec.get("is_active", True):
                return _verify_password(clean, rec["password_hash"], rec["salt"])
            if self.db:
                try:
                    stmt = select(User).where(User.email == email.strip().lower(), User.is_deleted == False)
                    user_obj = (await self.db.execute(stmt)).scalar_one_or_none()
                    if user_obj and user_obj.is_superuser and user_obj.is_active:
                        stored = user_obj.password_hash or ""
                        if ":" in stored:
                            salt, pwd_hash = stored.split(":", 1)
                            return _verify_password(clean, pwd_hash, salt)
                except Exception as exc:
                    logger.warning("DB verify_ceo_pin check error", error=str(exc))
            return False

        for _, rec in users.items():
            if rec.get("role") == "CEO" and rec.get("is_active", True):
                if _verify_password(clean, rec["password_hash"], rec["salt"]):
                    return True

        return False

    def create_user(self, creator_role: str, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """CEO only: Create Manager, Admin, or Employee account."""
        if creator_role != "CEO":
            raise AuthenticationError(message="CEO Authorization Required to create new user accounts.")

        email_clean = user_data["email"].strip().lower()
        store = self._load_identity_store()
        users = store.get("users", {})

        if email_clean in users:
            raise AuthenticationError(message=f"User account {email_clean} already exists.")

        role = user_data.get("role", "EMPLOYEE").upper()
        if role not in ["ADMIN", "MANAGER", "EMPLOYEE"]:
            raise AuthenticationError(message="Invalid role. Must be ADMIN, MANAGER, or EMPLOYEE.")

        pwd_hash_info = _hash_password(user_data["password"])
        new_id = str(uuid.uuid4())

        user_rec = {
            "id": new_id,
            "email": email_clean,
            "full_name": user_data.get("full_name", email_clean.split("@")[0].capitalize()),
            "role": role,
            "is_superuser": False,
            "is_active": True,
            "password_hash": pwd_hash_info["hash"],
            "salt": pwd_hash_info["salt"],
            "company": user_data.get("company", "YDB AI Agency"),
            "timezone": user_data.get("timezone", "UTC"),
            "currency": user_data.get("currency", "USD"),
            "language": user_data.get("language", "en"),
            "created_at": datetime.utcnow().isoformat()
        }

        users[email_clean] = user_rec
        store["users"] = users
        store["audit_logs"].append({
            "event": "USER_CREATED",
            "email": email_clean,
            "role": role,
            "created_by": "CEO",
            "timestamp": datetime.utcnow().isoformat()
        })
        self._save_identity_store(store)

        return {"success": True, "message": f"User {email_clean} created successfully.", "user_id": new_id}

    def list_users(self, creator_role: str) -> List[Dict[str, Any]]:
        """CEO/Admin: List all registered user accounts."""
        if creator_role not in ["CEO", "ADMIN"]:
            raise AuthenticationError(message="Authorization Required to view user directory.")

        store = self._load_identity_store()
        users = store.get("users", {})
        res = []
        for email, rec in users.items():
            res.append({
                "id": rec["id"],
                "email": rec["email"],
                "full_name": rec.get("full_name", ""),
                "role": rec.get("role", "EMPLOYEE"),
                "is_active": rec.get("is_active", True),
                "company": rec.get("company", ""),
                "timezone": rec.get("timezone", "UTC"),
                "created_at": rec.get("created_at", "")
            })
        return res

    def set_user_status(self, creator_role: str, target_email: str, is_active: bool) -> Dict[str, Any]:
        """CEO only: Enable or Disable user account."""
        if creator_role != "CEO":
            raise AuthenticationError(message="CEO Authorization Required to modify user access status.")

        email_clean = target_email.strip().lower()
        store = self._load_identity_store()
        users = store.get("users", {})

        if email_clean not in users:
            raise ResourceNotFoundError("User", email_clean)

        if users[email_clean].get("role") == "CEO":
            raise AuthenticationError(message="Cannot disable the CEO account.")

        users[email_clean]["is_active"] = is_active
        store["users"] = users
        store["audit_logs"].append({
            "event": "USER_STATUS_UPDATED",
            "target_email": email_clean,
            "is_active": is_active,
            "timestamp": datetime.utcnow().isoformat()
        })
        self._save_identity_store(store)

        return {"success": True, "target_email": email_clean, "is_active": is_active}

    def update_profile(self, email: str, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """User profile update (Role remains strictly read-only)."""
        email_clean = email.strip().lower()
        store = self._load_identity_store()
        users = store.get("users", {})

        if email_clean not in users:
            raise ResourceNotFoundError("User", email_clean)

        rec = users[email_clean]
        rec["full_name"] = profile_data.get("full_name", rec.get("full_name"))
        rec["company"] = profile_data.get("company", rec.get("company"))
        rec["timezone"] = profile_data.get("timezone", rec.get("timezone"))
        rec["currency"] = profile_data.get("currency", rec.get("currency"))
        rec["language"] = profile_data.get("language", rec.get("language"))
        rec["profile_photo"] = profile_data.get("profile_photo", rec.get("profile_photo"))
        # Role is NOT modified (read-only)

        store["users"][email_clean] = rec
        self._save_identity_store(store)

        return {
            "id": rec["id"],
            "email": rec["email"],
            "full_name": rec["full_name"],
            "role": rec["role"],
            "company": rec.get("company"),
            "timezone": rec.get("timezone"),
            "currency": rec.get("currency"),
            "language": rec.get("language"),
            "profile_photo": rec.get("profile_photo")
        }

    def change_password(self, email: str, current_pwd: str, new_pwd: str) -> Dict[str, Any]:
        """User password change requiring current password verification."""
        email_clean = email.strip().lower()
        store = self._load_identity_store()
        users = store.get("users", {})

        if email_clean not in users:
            raise ResourceNotFoundError("User", email_clean)

        rec = users[email_clean]
        if not _verify_password(current_pwd, rec["password_hash"], rec["salt"]):
            raise AuthenticationError(message="Current password is incorrect.")

        pwd_info = _hash_password(new_pwd)
        rec["password_hash"] = pwd_info["hash"]
        rec["salt"] = pwd_info["salt"]
        store["users"][email_clean] = rec
        store["audit_logs"].append({
            "event": "PASSWORD_CHANGED",
            "email": email_clean,
            "timestamp": datetime.utcnow().isoformat()
        })
        self._save_identity_store(store)

        return {"success": True, "message": "Password changed successfully."}


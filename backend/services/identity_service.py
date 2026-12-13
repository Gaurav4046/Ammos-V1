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
from sqlalchemy import func, select
from jose import jwt, JWTError

from backend.config import settings
from backend.models.identity import User, Role, UserRole, Session, UserMetadata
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
            try:
                os.makedirs(storage_dir, exist_ok=True)
            except OSError as exc:
                logger.warning("Could not initialize local identity storage directory", error=str(exc))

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

    def _has_real_db(self) -> bool:
        return isinstance(self.db, AsyncSession)

    async def _db_get_or_create_role(self, role_name: str, description: Optional[str] = None) -> Role:
        role_upper = role_name.strip().upper()
        role_res = await self.db.execute(select(Role).where(Role.name == role_upper, Role.is_deleted == False))
        role_obj = role_res.scalar_one_or_none()
        if not role_obj:
            role_obj = Role(name=role_upper, description=description or f"{role_upper} Role")
            self.db.add(role_obj)
            await self.db.flush()
        return role_obj

    async def _db_get_user_by_email(self, email_clean: str) -> Optional[User]:
        stmt = select(User).where(func.lower(User.email) == email_clean, User.is_deleted == False)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def _self_heal_identity_schema_if_needed(self) -> bool:
        """Repair missing identity tables/soft-delete columns on existing DB sessions if migrations were deferred."""
        if not self._has_real_db():
            return False
        from backend.database import ensure_identity_schema_parity

        await self.db.rollback()
        conn = await self.db.connection()
        await ensure_identity_schema_parity(conn=conn)
        await self.db.commit()
        return True

    async def _db_get_user_role(self, user_obj: User) -> str:
        stmt = (
            select(Role.name)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(UserRole.user_id == user_obj.id, Role.is_deleted == False)
            .limit(1)
        )
        role_name = (await self.db.execute(stmt)).scalar_one_or_none()
        if role_name:
            return str(role_name).upper()
        return "CEO" if user_obj.is_superuser else "EMPLOYEE"

    async def _db_get_user_metadata(self, user_id: uuid.UUID) -> Dict[str, Optional[str]]:
        stmt = select(UserMetadata).where(UserMetadata.user_id == user_id)
        rows = (await self.db.execute(stmt)).scalars().all()
        return {r.key: r.value for r in rows}

    async def _db_upsert_user_metadata(self, user_id: uuid.UUID, updates: Dict[str, Optional[str]]) -> None:
        stmt = select(UserMetadata).where(UserMetadata.user_id == user_id)
        existing = {r.key: r for r in (await self.db.execute(stmt)).scalars().all()}
        for k, v in updates.items():
            if v is None:
                continue
            val_str = str(v)
            if k in existing:
                existing[k].value = val_str
            else:
                self.db.add(UserMetadata(user_id=user_id, key=k, value=val_str))
        await self.db.flush()

    async def _db_mirror_user_record(self, rec: Dict[str, Any]) -> User:
        email_clean = rec["email"].strip().lower()
        existing = await self._db_get_user_by_email(email_clean)
        if existing:
            return existing
        user_id = uuid.UUID(str(rec["id"]))
        role_name = str(rec.get("role", "EMPLOYEE")).upper()
        role_obj = await self._db_get_or_create_role(role_name)
        combined_hash = f"{rec['salt']}:{rec['password_hash']}"
        db_user = User(
            id=user_id,
            email=email_clean,
            password_hash=combined_hash,
            full_name=rec.get("full_name") or email_clean.split("@")[0].capitalize(),
            is_active=True if rec.get("is_active") is None else bool(rec.get("is_active")),
            is_superuser=bool(rec.get("is_superuser", role_name == "CEO")),
            avatar_url=rec.get("profile_photo") or None,
        )
        self.db.add(db_user)
        await self.db.flush()
        self.db.add(UserRole(user_id=db_user.id, role_id=role_obj.id))
        await self.db.flush()
        await self._db_upsert_user_metadata(
            db_user.id,
            {
                "company": rec.get("company") or rec.get("company_name"),
                "timezone": rec.get("timezone"),
                "currency": rec.get("currency"),
                "language": rec.get("language"),
                "profile_photo": rec.get("profile_photo"),
            },
        )
        return db_user

    def is_system_initialized(self) -> bool:
        """Returns True if CEO account has been set up via First Setup Wizard."""
        store = self._load_identity_store()
        return bool(store.get("initialized", False) and len(store.get("users", {})) > 0)

    async def is_system_initialized_async(self) -> bool:
        """Check SQL database (persistent source of truth) and local store for existing users."""
        if self._has_real_db():
            try:
                res = await self.db.execute(select(User.id).where(User.is_deleted == False).limit(1))
                if res.scalar_one_or_none() is not None:
                    return True
            except Exception as exc:
                logger.warning("DB initialization check fallback", error=str(exc))
        return self.is_system_initialized()

    def _validate_setup_fields(self, setup_data: Dict[str, Any]) -> None:
        if settings.SETUP_BOOTSTRAP_TOKEN:
            provided = setup_data.get("bootstrap_token") or ""
            if not hmac.compare_digest(provided, settings.SETUP_BOOTSTRAP_TOKEN):
                raise AuthorizationError(message="Invalid or missing setup bootstrap token.")

        email = setup_data.get("email", "").strip().lower()
        password = (setup_data.get("password") or "").strip()
        if not email or "@" not in email:
            raise BusinessRuleValidationError(message="A valid executive email address is required.", error_id="ERR_SETUP_EMAIL")
        if len(password) < 8:
            raise BusinessRuleValidationError(message="Password must be at least 8 characters long.", error_id="ERR_SETUP_PWD")

    def _validate_bootstrap_request(self, setup_data: Dict[str, Any]) -> None:
        if self.is_system_initialized():
            raise AuthorizationError(
                message="System is already initialized. First-run CEO setup is locked."
            )
        self._validate_setup_fields(setup_data)

    def create_first_ceo_account(self, setup_data: Dict[str, Any]) -> Dict[str, Any]:
        """First Run Setup Wizard handler for CEO account creation (locked once initialized)."""
        self._validate_bootstrap_request(setup_data)
        store = self._load_identity_store()

        email = setup_data.get("email", "").strip().lower()
        password = (setup_data.get("password") or "").strip()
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
        """Async First Run Setup persisting CEO account to PostgreSQL/SQLite + local JSON cache."""
        if await self.is_system_initialized_async():
            raise AuthorizationError(
                message="System is already initialized. First-run CEO setup is locked."
            )
        self._validate_setup_fields(setup_data)
        res = self.create_first_ceo_account(setup_data)
        if self._has_real_db():
            user_id = uuid.UUID(res["user"]["id"])
            store_rec = self._load_identity_store()["users"][res["user"]["email"]]
            combined_hash = f"{store_rec['salt']}:{store_rec['password_hash']}"
            ceo_role = await self._db_get_or_create_role("CEO", "Chief Executive Officer (Level 7 Authority)")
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
            await self._db_upsert_user_metadata(
                db_user.id,
                {
                    "company": res["user"].get("company_name"),
                    "timezone": setup_data.get("timezone", "UTC"),
                    "currency": setup_data.get("currency", "USD"),
                    "language": setup_data.get("language", "en"),
                },
            )
        return res

    async def authenticate_user(
        self, email: str, password_plain: str, remember_me: bool = False
    ) -> Dict[str, Any]:
        """Authenticate user against persistent PostgreSQL DB (primary) or local store fallback."""
        email_clean = email.strip().lower()
        pwd_clean = password_plain.strip()

        if not email_clean or not pwd_clean:
            raise AuthenticationError(message="Invalid email or password.")

        store = self._load_identity_store()
        users = store.get("users", {})
        user_info = None
        db_checked_found = False

        # 1. Persistent Database Authentication (Primary in Cloud / Production)
        if self._has_real_db():
            user_obj = await self._db_get_user_by_email(email_clean)
            if user_obj is not None:
                db_checked_found = True
                if not user_obj.is_active:
                    raise AuthenticationError(message="Account is disabled. Access denied.")

                stored = user_obj.password_hash or ""
                if ":" in stored:
                    salt, pwd_hash = stored.split(":", 1)
                else:
                    salt, pwd_hash = "", stored

                if _verify_password(pwd_clean, pwd_hash, salt):
                    role_name = await self._db_get_user_role(user_obj)
                    meta = await self._db_get_user_metadata(user_obj.id)
                    user_info = {
                        "id": str(user_obj.id),
                        "email": user_obj.email,
                        "full_name": user_obj.full_name,
                        "role": role_name,
                        "is_superuser": bool(user_obj.is_superuser or role_name == "CEO"),
                        "company": meta.get("company") or "YDB AI Enterprise",
                        "timezone": meta.get("timezone") or "UTC",
                        "currency": meta.get("currency") or "USD",
                        "language": meta.get("language") or "en",
                        "profile_photo": meta.get("profile_photo") or (user_obj.avatar_url or ""),
                    }

        # 2. Local Identity Store fallback (only when user is not yet in SQL DB or no real DB session)
        if not user_info and not db_checked_found and email_clean in users:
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
                    "company": record.get("company") or record.get("company_name") or "YDB AI Enterprise",
                    "timezone": record.get("timezone", "UTC"),
                    "currency": record.get("currency", "USD"),
                    "language": record.get("language", "en"),
                    "profile_photo": record.get("profile_photo", ""),
                }
                if self._has_real_db():
                    try:
                        await self._db_mirror_user_record(record)
                    except Exception as exc:
                        logger.warning("Could not backfill local user into SQL DB", error=str(exc))

        if not user_info:
            if not await self.is_system_initialized_async():
                raise AuthenticationError(message="System uninitialized. Please complete the First Setup Wizard.")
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

        # Log audit non-fatally to local JSON store if writable
        store.setdefault("audit_logs", []).append({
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
        """Decode token and verify active user session against persistent DB or local store."""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
            email = (payload.get("email") or "").strip().lower()
            if self._has_real_db() and email:
                user_obj = await self._db_get_user_by_email(email)
                if user_obj is not None:
                    if not user_obj.is_active:
                        raise AuthenticationError(message="Account is disabled.")
                    role_name = await self._db_get_user_role(user_obj)
                    return {
                        "valid": True,
                        "user": {
                            "id": str(user_obj.id),
                            "email": user_obj.email,
                            "full_name": user_obj.full_name,
                            "role": role_name,
                            "is_superuser": bool(user_obj.is_superuser or role_name == "CEO"),
                        },
                    }

            store = self._load_identity_store()
            users = store.get("users", {})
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
            email_clean = email.strip().lower()
            if self._has_real_db():
                user_obj = await self._db_get_user_by_email(email_clean)
                if user_obj is not None:
                    if not user_obj.is_active:
                        return False
                    role_name = await self._db_get_user_role(user_obj)
                    if role_name == "CEO" or user_obj.is_superuser:
                        stored = user_obj.password_hash or ""
                        if ":" in stored:
                            salt, pwd_hash = stored.split(":", 1)
                            return _verify_password(clean, pwd_hash, salt)
                    return False

            rec = users.get(email_clean)
            if rec and rec.get("role") == "CEO" and rec.get("is_active", True):
                return _verify_password(clean, rec["password_hash"], rec["salt"])
            return False

        if self._has_real_db():
            res = await self.db.execute(select(User).where(User.is_superuser == True, User.is_active == True, User.is_deleted == False))
            for user_obj in res.scalars().all():
                stored = user_obj.password_hash or ""
                if ":" in stored:
                    salt, pwd_hash = stored.split(":", 1)
                    if _verify_password(clean, pwd_hash, salt):
                        return True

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

    async def get_me_async(self, user_ctx: Dict[str, Any]) -> Dict[str, Any]:
        """Return active authenticated session context enriched from persistent DB."""
        email_clean = (user_ctx.get("email") or "").strip().lower()
        if self._has_real_db() and email_clean:
            user_obj = await self._db_get_user_by_email(email_clean)
            if user_obj is not None:
                if not user_obj.is_active:
                    raise AuthenticationError(message="Account is disabled. Access denied.")
                role_name = await self._db_get_user_role(user_obj)
                meta = await self._db_get_user_metadata(user_obj.id)
                return {
                    **user_ctx,
                    "sub": str(user_obj.id),
                    "id": str(user_obj.id),
                    "email": user_obj.email,
                    "full_name": user_obj.full_name,
                    "role": role_name,
                    "is_superuser": bool(user_obj.is_superuser or role_name == "CEO"),
                    "company": meta.get("company"),
                    "timezone": meta.get("timezone", "UTC"),
                    "currency": meta.get("currency", "USD"),
                    "language": meta.get("language", "en"),
                    "profile_photo": meta.get("profile_photo") or user_obj.avatar_url,
                }
        return user_ctx

    async def create_user_async(self, creator_role: str, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """CEO only: Create Admin, Manager, Employee, or Viewer account persistently in DB + JSON cache."""
        if str(creator_role).upper() != "CEO":
            raise AuthenticationError(message="CEO Authorization Required to create new user accounts.")

        email_clean = user_data["email"].strip().lower()
        if not email_clean or "@" not in email_clean:
            raise BusinessRuleValidationError(message="A valid email address is required.", error_id="ERR_USER_EMAIL")
        password = user_data.get("password", "")
        if len(password) < 8:
            raise BusinessRuleValidationError(message="Password must be at least 8 characters long.", error_id="ERR_USER_PWD")

        role = str(user_data.get("role", "EMPLOYEE")).upper()
        if role not in ["ADMIN", "MANAGER", "EMPLOYEE", "VIEWER"]:
            raise AuthenticationError(message="Invalid role. Must be ADMIN, MANAGER, EMPLOYEE, or VIEWER.")

        if self._has_real_db():
            existing = await self._db_get_user_by_email(email_clean)
            if existing is not None:
                raise AuthenticationError(message=f"User account {email_clean} already exists.")

        store = self._load_identity_store()
        users = store.get("users", {})
        if email_clean in users and not self._has_real_db():
            raise AuthenticationError(message=f"User account {email_clean} already exists.")

        pwd_hash_info = _hash_password(password)
        new_id = str(uuid.uuid4())
        full_name = user_data.get("full_name", email_clean.split("@")[0].capitalize())

        if self._has_real_db():
            role_obj = await self._db_get_or_create_role(role)
            db_user = User(
                id=uuid.UUID(new_id),
                email=email_clean,
                password_hash=f"{pwd_hash_info['salt']}:{pwd_hash_info['hash']}",
                full_name=full_name,
                is_active=True,
                is_superuser=False,
            )
            self.db.add(db_user)
            await self.db.flush()
            self.db.add(UserRole(user_id=db_user.id, role_id=role_obj.id))
            await self.db.flush()
            await self._db_upsert_user_metadata(
                db_user.id,
                {
                    "company": user_data.get("company", "YDB AI Agency"),
                    "timezone": user_data.get("timezone", "UTC"),
                    "currency": user_data.get("currency", "USD"),
                    "language": user_data.get("language", "en"),
                },
            )

        users[email_clean] = {
            "id": new_id,
            "email": email_clean,
            "full_name": full_name,
            "role": role,
            "is_superuser": False,
            "is_active": True,
            "password_hash": pwd_hash_info["hash"],
            "salt": pwd_hash_info["salt"],
            "company": user_data.get("company", "YDB AI Agency"),
            "timezone": user_data.get("timezone", "UTC"),
            "currency": user_data.get("currency", "USD"),
            "language": user_data.get("language", "en"),
            "created_at": datetime.utcnow().isoformat(),
        }
        store["users"] = users
        store.setdefault("audit_logs", []).append({
            "event": "USER_CREATED",
            "email": email_clean,
            "role": role,
            "created_by": "CEO",
            "timestamp": datetime.utcnow().isoformat(),
        })
        self._save_identity_store(store)
        return {"success": True, "message": f"User {email_clean} created successfully.", "user_id": new_id}

    async def list_users_async(self, creator_role: str) -> List[Dict[str, Any]]:
        """CEO/Admin: List all registered user accounts from DB (primary) or JSON store."""
        if str(creator_role).upper() not in ["CEO", "ADMIN"]:
            raise AuthenticationError(message="Authorization Required to view user directory.")

        if self._has_real_db():
            db_users = (await self.db.execute(select(User).where(User.is_deleted == False).order_by(User.created_at.asc()))).scalars().all()
            if db_users:
                res = []
                for u in db_users:
                    role_name = await self._db_get_user_role(u)
                    meta = await self._db_get_user_metadata(u.id)
                    res.append({
                        "id": str(u.id),
                        "email": u.email,
                        "full_name": u.full_name,
                        "role": role_name,
                        "is_active": u.is_active,
                        "company": meta.get("company", ""),
                        "timezone": meta.get("timezone", "UTC"),
                        "created_at": u.created_at.isoformat() if u.created_at else "",
                    })
                return res
        return self.list_users(creator_role)

    async def set_user_status_async(self, creator_role: str, target_email: str, is_active: bool) -> Dict[str, Any]:
        """CEO only: Enable or disable user account persistently in DB + JSON cache."""
        if str(creator_role).upper() != "CEO":
            raise AuthenticationError(message="CEO Authorization Required to modify user access status.")

        email_clean = target_email.strip().lower()
        found_in_db = False

        if self._has_real_db():
            user_obj = await self._db_get_user_by_email(email_clean)
            if user_obj is not None:
                found_in_db = True
                role_name = await self._db_get_user_role(user_obj)
                if role_name == "CEO" or user_obj.is_superuser:
                    raise AuthenticationError(message="Cannot disable the CEO account.")
                user_obj.is_active = is_active
                await self.db.flush()

        store = self._load_identity_store()
        users = store.get("users", {})
        if not found_in_db and email_clean not in users:
            raise ResourceNotFoundError("User", email_clean)

        if email_clean in users:
            if users[email_clean].get("role") == "CEO":
                raise AuthenticationError(message="Cannot disable the CEO account.")
            users[email_clean]["is_active"] = is_active
            store["users"] = users
            store.setdefault("audit_logs", []).append({
                "event": "USER_STATUS_UPDATED",
                "target_email": email_clean,
                "is_active": is_active,
                "timestamp": datetime.utcnow().isoformat(),
            })
            self._save_identity_store(store)

        return {"success": True, "target_email": email_clean, "is_active": is_active}

    async def update_profile_async(self, email: str, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Persist user profile updates in DB + JSON store (Role remains strictly read-only)."""
        email_clean = email.strip().lower()
        db_user = await self._db_get_user_by_email(email_clean) if self._has_real_db() else None

        store = self._load_identity_store()
        users = store.get("users", {})
        rec = users.get(email_clean)

        if db_user is None and rec is None:
            raise ResourceNotFoundError("User", email_clean)

        if db_user is not None:
            if profile_data.get("full_name") is not None:
                db_user.full_name = profile_data["full_name"]
            if profile_data.get("profile_photo") is not None:
                db_user.avatar_url = profile_data["profile_photo"]
            await self.db.flush()
            await self._db_upsert_user_metadata(
                db_user.id,
                {
                    "company": profile_data.get("company"),
                    "timezone": profile_data.get("timezone"),
                    "currency": profile_data.get("currency"),
                    "language": profile_data.get("language"),
                    "profile_photo": profile_data.get("profile_photo"),
                },
            )
            role_name = await self._db_get_user_role(db_user)
            meta = await self._db_get_user_metadata(db_user.id)

        if rec is not None:
            for field in ["full_name", "company", "timezone", "currency", "language", "profile_photo"]:
                if field in profile_data and profile_data[field] is not None:
                    rec[field] = profile_data[field]
            store["users"][email_clean] = rec
            self._save_identity_store(store)

        if db_user is not None:
            return {
                "id": str(db_user.id),
                "email": db_user.email,
                "full_name": db_user.full_name,
                "role": role_name,
                "company": meta.get("company"),
                "timezone": meta.get("timezone"),
                "currency": meta.get("currency"),
                "language": meta.get("language"),
                "profile_photo": meta.get("profile_photo") or db_user.avatar_url,
            }
        return self.update_profile(email_clean, profile_data)

    async def change_password_async(self, email: str, current_pwd: str, new_pwd: str) -> Dict[str, Any]:
        """Verify current password and persist new PBKDF2 hash in DB + local cache."""
        email_clean = email.strip().lower()
        if len(new_pwd or "") < 8:
            raise BusinessRuleValidationError(message="New password must be at least 8 characters long.", error_id="ERR_PWD_LEN")

        db_user = await self._db_get_user_by_email(email_clean) if self._has_real_db() else None
        store = self._load_identity_store()
        users = store.get("users", {})
        rec = users.get(email_clean)

        if db_user is None and rec is None:
            raise ResourceNotFoundError("User", email_clean)

        verified = False
        if db_user is not None:
            stored = db_user.password_hash or ""
            if ":" in stored:
                salt, pwd_hash = stored.split(":", 1)
                verified = _verify_password(current_pwd, pwd_hash, salt)
        elif rec is not None:
            verified = _verify_password(current_pwd, rec["password_hash"], rec["salt"])

        if not verified:
            raise AuthenticationError(message="Current password is incorrect.")

        pwd_info = _hash_password(new_pwd)
        if db_user is not None:
            db_user.password_hash = f"{pwd_info['salt']}:{pwd_info['hash']}"
            await self.db.flush()

        if rec is not None:
            rec["password_hash"] = pwd_info["hash"]
            rec["salt"] = pwd_info["salt"]
            store["users"][email_clean] = rec
        store.setdefault("audit_logs", []).append({
            "event": "PASSWORD_CHANGED",
            "email": email_clean,
            "timestamp": datetime.utcnow().isoformat(),
        })
        self._save_identity_store(store)
        return {"success": True, "message": "Password changed successfully."}

    @staticmethod
    def _get_configured_ceo_reset_token() -> str:
        """Read one-time CEO password reset token from configuration/environment without exposing it."""
        if settings.CEO_PASSWORD_RESET_TOKEN is not None:
            return settings.CEO_PASSWORD_RESET_TOKEN.strip()
        return os.environ.get("CEO_PASSWORD_RESET_TOKEN", "").strip()

    async def recover_ceo_password_async(
        self, email: str, reset_token: str, new_password: str
    ) -> Dict[str, Any]:
        """
        Securely reset an active CEO account password using a one-time env token.
        Updates the real `users.password_hash` record in PostgreSQL, consumes the token digest,
        synchronizes `identity_store.json`, and records non-secret audit logs.
        Automatically heals missing identity columns/tables if a Render DB skipped startup migrations.
        """
        try:
            return await self._recover_ceo_password_impl(email=email, reset_token=reset_token, new_password=new_password)
        except Exception as exc:
            err_lower = str(exc).lower()
            is_schema_mismatch = any(
                marker in err_lower
                for marker in ("is_deleted", "undefinedcolumn", "undefinedtable", "does not exist", "no such column", "no such table")
            )
            if self._has_real_db() and is_schema_mismatch:
                logger.warning("Identity DB schema parity mismatch detected during recovery; attempting idempotent repair")
                await self._self_heal_identity_schema_if_needed()
                return await self._recover_ceo_password_impl(email=email, reset_token=reset_token, new_password=new_password)
            raise

    async def _recover_ceo_password_impl(
        self, email: str, reset_token: str, new_password: str
    ) -> Dict[str, Any]:
        email_clean = (email or "").strip().lower()
        configured_token = self._get_configured_ceo_reset_token()
        if not configured_token:
            logger.warning("CEO password recovery attempted while CEO_PASSWORD_RESET_TOKEN is unset")
            raise AuthorizationError(
                message="CEO password recovery is disabled because CEO_PASSWORD_RESET_TOKEN is not configured."
            )

        provided_clean = (reset_token or "").strip()
        if not provided_clean or not hmac.compare_digest(provided_clean, configured_token):
            logger.warning("CEO password recovery rejected due to invalid reset token", email=email_clean)
            raise AuthorizationError(message="Invalid CEO password reset token.")

        token_digest = hashlib.sha256(configured_token.encode("utf-8")).hexdigest()
        store = self._load_identity_store()
        used_tokens = list(store.get("used_reset_tokens", []))

        token_already_used = token_digest in used_tokens
        if not token_already_used and self._has_real_db():
            consumed_stmt = (
                select(UserMetadata.id)
                .where(
                    UserMetadata.key == "ceo_reset_token_used_sha256",
                    UserMetadata.value == token_digest,
                )
                .limit(1)
            )
            if (await self.db.execute(consumed_stmt)).scalar_one_or_none() is not None:
                token_already_used = True

        if token_already_used:
            logger.warning("CEO password recovery rejected: one-time token already consumed", email=email_clean)
            raise AuthorizationError(
                message="One-time CEO password reset token has already been used. Rotate CEO_PASSWORD_RESET_TOKEN to issue a new reset."
            )

        if not email_clean or "@" not in email_clean:
            raise BusinessRuleValidationError(
                message="A valid executive email address is required.",
                error_id="ERR_RECOVERY_EMAIL",
            )

        clean_pwd = (new_password or "").strip()
        if len(clean_pwd) < 8:
            raise BusinessRuleValidationError(
                message="New password must be at least 8 characters long.",
                error_id="ERR_PWD_LEN",
            )

        db_user = await self._db_get_user_by_email(email_clean) if self._has_real_db() else None
        users = store.get("users", {})
        rec = users.get(email_clean)

        if db_user is None and rec is None:
            logger.warning("CEO password recovery rejected: target account not found", email=email_clean)
            raise ResourceNotFoundError("User", email_clean)

        meta: Dict[str, Optional[str]] = {}
        role_name = "CEO"
        if db_user is not None:
            if not db_user.is_active:
                raise AuthorizationError(message="Target CEO account is disabled.")
            role_name = await self._db_get_user_role(db_user)
            if role_name != "CEO" and not db_user.is_superuser:
                logger.warning("CEO password recovery rejected for non-CEO account", email=email_clean, role=role_name)
                raise AuthorizationError(message="Password recovery is restricted to active CEO accounts.")
            meta = await self._db_get_user_metadata(db_user.id)
        elif rec is not None:
            if rec.get("is_active", True) is False:
                raise AuthorizationError(message="Target CEO account is disabled.")
            rec_role = str(rec.get("role", "")).upper()
            if rec_role != "CEO" and not rec.get("is_superuser", False):
                logger.warning("CEO password recovery rejected for non-CEO account", email=email_clean, role=rec_role)
                raise AuthorizationError(message="Password recovery is restricted to active CEO accounts.")

        pwd_info = _hash_password(clean_pwd)
        now_iso = datetime.utcnow().isoformat()
        combined_hash = f"{pwd_info['salt']}:{pwd_info['hash']}"

        if self._has_real_db():
            if db_user is None and rec is not None:
                db_user = await self._db_mirror_user_record(rec)
            db_user.password_hash = combined_hash
            db_user.version = (db_user.version or 1) + 1
            self.db.add(
                UserMetadata(
                    user_id=db_user.id,
                    key="ceo_reset_token_used_sha256",
                    value=token_digest,
                    attributes={"consumed_at": now_iso, "event": "CEO_PASSWORD_RECOVERY_EXECUTED"},
                )
            )
            await self._db_upsert_user_metadata(
                db_user.id,
                {"last_password_recovery_at": now_iso},
            )
            await self.db.flush()

        if rec is None and db_user is not None:
            rec = {
                "id": str(db_user.id),
                "email": db_user.email,
                "full_name": db_user.full_name,
                "company_name": meta.get("company") or "YDB AI Enterprise",
                "company": meta.get("company") or "YDB AI Enterprise",
                "role": role_name,
                "is_superuser": True,
                "is_active": True,
                "timezone": meta.get("timezone") or "UTC",
                "currency": meta.get("currency") or "USD",
                "language": meta.get("language") or "en",
                "profile_photo": meta.get("profile_photo") or (db_user.avatar_url or ""),
                "created_at": db_user.created_at.isoformat() if db_user.created_at else now_iso,
            }

        if rec is not None:
            rec["password_hash"] = pwd_info["hash"]
            rec["salt"] = pwd_info["salt"]
            rec["updated_at"] = now_iso
            store["initialized"] = True
            store.setdefault("users", {})[email_clean] = rec

        if token_digest not in used_tokens:
            used_tokens.append(token_digest)
        store["used_reset_tokens"] = used_tokens
        store.setdefault("audit_logs", []).append({
            "event": "CEO_PASSWORD_RECOVERY_EXECUTED",
            "email": email_clean,
            "role": "CEO",
            "timestamp": now_iso,
        })
        self._save_identity_store(store)
        logger.info("CEO password recovery completed", email=email_clean, db_updated=bool(self._has_real_db()))
        return {
            "success": True,
            "message": "CEO password recovered successfully.",
            "email": email_clean,
        }


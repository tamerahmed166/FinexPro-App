from datetime import datetime
from typing import Dict, Optional, Tuple, Union

from sqlalchemy.orm import Session

from core.company_code import find_company_by_code, generate_unique_company_code, normalize_company_code
from core.security import create_access_token, hash_password, verify_password
from models.company import Company
from models.user import User
from repositories.user_repo import UserRepository
from services.refresh_token_service import issue_new_refresh_token, rotate_refresh_token


class AuthService:
    def __init__(self) -> None:
        self.repo = UserRepository()

    def _build_auth_payload(self, db: Session, user: User) -> Dict:
        token = create_access_token({"sub": str(user.id), "username": user.username})
        is_pa = int(getattr(user, "is_platform_admin", 0) or 0) == 1
        company = None if is_pa else self.repo.company_for_user(db, user)
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role,
                "role_ar": "مدير المنصة" if is_pa else ("مدير النظام" if user.role == "admin" else user.role),
                "company_id": user.company_id,
                "company_name": company.name if company else None,
                "company_tax_number": company.tax_number if company else None,
                "company_code": getattr(company, "company_code", None) if company else None,
                "is_platform_admin": 1 if is_pa else 0,
            },
        }

    def login(
        self,
        db: Session,
        username: str,
        password: str,
        company_code: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Optional[Dict]:
        user = self._resolve_user_for_login(db, username, company_code)
        if not user or not verify_password(password, user.password_hash):
            return None
        if user.status != "active":
            return None

        if not user.password_hash.startswith("$2"):
            user.password_hash = hash_password(password)

        user.last_login_at = datetime.utcnow()
        db.commit()
        db.refresh(user)

        is_pa = int(getattr(user, "is_platform_admin", 0) or 0) == 1
        company = None if is_pa else self.repo.company_for_user(db, user)
        if not is_pa and company and int(getattr(company, "is_active", 1) or 0) != 1:
            return None

        payload = self._build_auth_payload(db, user)
        payload["refresh_token"] = issue_new_refresh_token(db, user.id, user_agent=user_agent)
        return payload

    def refresh_session(self, db: Session, refresh_token: str, user_agent: Optional[str] = None) -> Optional[Dict]:
        def _build(d: Session, user: User) -> Dict:
            return self._build_auth_payload(d, user)

        return rotate_refresh_token(db, refresh_token, _build, user_agent=user_agent)

    def register(
        self,
        db: Session,
        company_name: str,
        tax_number: str,
        username: str,
        password: str,
        full_name: str,
        email: Optional[str],
    ) -> Union[Tuple[bool, str], Tuple[bool, dict]]:
        if db.query(Company).filter(Company.tax_number == tax_number).first():
            return False, "tax_exists"

        company = Company(name=company_name, tax_number=tax_number, currency="EGP")
        db.add(company)
        db.flush()
        company.company_code = generate_unique_company_code(db)
        db.flush()

        if self.repo.get_by_company_and_username(db, company.id, username):
            return False, "user_exists"

        user = User(
            username=username,
            password_hash=hash_password(password),
            full_name=full_name,
            email=email,
            role="admin",
            role_id=1,
            company_id=company.id,
            status="active",
            is_active=1,
        )
        db.add(user)
        db.commit()

        # Step 3: Initialize Company-Specific Database (Layer 3)
        from database.tenant_manager import TenantManager
        try:
            TenantManager.init_tenant_db(company.id)
            company.db_file_path = TenantManager.get_storage_label(company.id)
            db.commit()
        except Exception as e:
            print(f"[auth] WARNING: Failed to initialize tenant DB: {e}")
            # We don't fail registration, but we should log it. 
            # In production, we might want to rollback or queue for retry.

        return True, {
            "message": "تم التسجيل بنجاح",
            "company_id": company.id,
            "user_id": user.id,
            "company_code": company.company_code,
        }

    def _resolve_user_for_login(
        self, db: Session, username: str, company_code: Optional[str]
    ) -> Optional[User]:
        norm = normalize_company_code(company_code)
        if norm:
            co = find_company_by_code(db, norm)
            if not co:
                return None
            return self.repo.get_by_company_and_username(db, co.id, username)

        matches = db.query(User).filter(User.username == username).all()
        if not matches:
            return None
        if len(matches) == 1:
            return matches[0]
        pas = [u for u in matches if int(getattr(u, "is_platform_admin", 0) or 0) == 1]
        if len(pas) == 1:
            return pas[0]
        return None

from datetime import datetime
from typing import Dict, Optional, Tuple, Union

from sqlalchemy.orm import Session

from core.security import create_access_token, hash_password, verify_password
from models.company import Company
from models.user import User
from repositories.user_repo import UserRepository


class AuthService:
    def __init__(self) -> None:
        self.repo = UserRepository()

    def login(self, db: Session, username: str, password: str) -> Optional[Dict]:
        user = self.repo.get_by_username(db, username)
        if not user or not verify_password(password, user.password_hash):
            return None
        if user.status != "active":
            return None

        if not user.password_hash.startswith("$2"):
            user.password_hash = hash_password(password)

        user.last_login_at = datetime.utcnow()
        db.commit()
        db.refresh(user)

        company = self.repo.company_for_user(db, user)
        token = create_access_token({"sub": str(user.id), "username": user.username})

        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role,
                "role_ar": "مدير النظام" if user.role == "admin" else user.role,
                "company_id": user.company_id,
                "company_name": company.name if company else None,
                "company_tax_number": company.tax_number if company else None,
            },
        }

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
        if self.repo.get_by_username(db, username):
            return False, "user_exists"

        company = Company(name=company_name, tax_number=tax_number, currency="EGP")
        db.add(company)
        db.flush()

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
            # Link the file path in registry
            company.db_file_path = str(TenantManager.get_db_path(company.id))
            db.commit()
        except Exception as e:
            print(f"[auth] WARNING: Failed to initialize tenant DB: {e}")
            # We don't fail registration, but we should log it. 
            # In production, we might want to rollback or queue for retry.

        return True, {"message": "تم التسجيل بنجاح", "company_id": company.id, "user_id": user.id}

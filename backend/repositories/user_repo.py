from typing import Optional

from sqlalchemy.orm import Session

from models.company import Company
from models.user import User


class UserRepository:
    def get_by_username(self, db: Session, username: str) -> Optional[User]:
        return db.query(User).filter(User.username == username).first()

    def get_by_company_and_username(self, db: Session, company_id: int, username: str) -> Optional[User]:
        return (
            db.query(User)
            .filter(User.company_id == company_id, User.username == username)
            .first()
        )

    def get_by_id(self, db: Session, user_id: int) -> Optional[User]:
        return db.query(User).filter(User.id == user_id).first()

    def company_for_user(self, db: Session, user: User) -> Optional[Company]:
        return db.query(Company).filter(Company.id == user.company_id).first()

import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.deps import get_current_user, get_db, require_roles
from models.bank import Bank
from models.user import User
from schemas.bank import BankUpdateBody

router = APIRouter()


@router.get("")
async def get_banks(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    banks = db.query(Bank).filter(Bank.company_id == current_user.company_id).all()
    result = []
    for bank in banks:
        templates = []
        if bank.templates:
            try:
                templates = json.loads(bank.templates)
            except json.JSONDecodeError:
                templates = []
        result.append(
            {
                "id": bank.id,
                "name": bank.name,
                "code": bank.code,
                "templates": templates,
                "company_id": bank.company_id,
            }
        )
    return result


@router.post("")
async def create_bank(
    name: str,
    code: Optional[str] = None,
    templates: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    bank = Bank(company_id=current_user.company_id, name=name, code=code, templates=templates)
    db.add(bank)
    db.commit()
    db.refresh(bank)
    return {"id": bank.id, "name": bank.name, "code": bank.code}


@router.put("/{bank_id}")
async def update_bank(
    bank_id: int,
    body: BankUpdateBody,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    bank = db.query(Bank).filter(Bank.id == bank_id, Bank.company_id == current_user.company_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail="البنك غير موجود")
    payload = body.model_dump(exclude_unset=True)
    if "name" in payload:
        bank.name = body.name
    if "code" in payload:
        bank.code = body.code
    # حدّث القوالب فقط إذا وُجدت في الطلب (حفظ القوالب يرسلها صراحةً)
    if "templates" in payload:
        t = payload["templates"]
        bank.templates = json.dumps(t, ensure_ascii=False) if t is not None else None
    db.commit()
    return {"message": "تم تحديث البنك"}


@router.delete("/{bank_id}")
async def delete_bank(
    bank_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    bank = db.query(Bank).filter(Bank.id == bank_id, Bank.company_id == current_user.company_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail="البنك غير موجود")
    db.delete(bank)
    db.commit()
    return {"message": "تم حذف البنك"}

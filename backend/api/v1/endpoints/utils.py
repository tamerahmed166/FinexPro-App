from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException
from num2words import num2words

from api.deps import get_current_user
from models.user import User

router = APIRouter()


@router.get("/amount-words")
async def amount_words(amount: float, _: User = Depends(get_current_user)) -> Dict[str, Any]:
    """تفقيط المبلغ بالعربية (جنيه / قرش) للاستخدام في الشيك."""
    if amount is None or amount < 0:
        raise HTTPException(status_code=400, detail="مبلغ غير صالح")
    try:
        cents_total = int(round(float(amount) * 100))
        int_part = cents_total // 100
        frac = cents_total % 100
        try:
            w_int = num2words(int_part, lang="ar")
        except Exception:
            w_int = num2words(int_part, lang="en")
        text = f"فقط {w_int} جنيه مصري"
        if frac > 0:
            try:
                w_frac = num2words(frac, lang="ar")
            except Exception:
                w_frac = num2words(frac, lang="en")
            text += f" و {w_frac} قرشاً"
        text += " لا غير"
        return {"text": text}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

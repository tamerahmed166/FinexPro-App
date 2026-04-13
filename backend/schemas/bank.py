from typing import Any, Optional, Union

from pydantic import BaseModel, field_validator


class BankUpdateBody(BaseModel):
    """تحديث بنك؛ القوالب (بما فيها صور base64) تُرسل في الجسم وليس في الاستعلام."""

    name: str
    code: Optional[Union[str, int]] = None
    templates: Optional[Any] = None

    @field_validator("code", mode="before")
    @classmethod
    def code_to_str(cls, v: Any) -> Optional[str]:
        if v is None or v == "":
            return None
        return str(v)

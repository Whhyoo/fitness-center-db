from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict, field_validator


class PhoneNumber(BaseModel):
    model_config = ConfigDict(frozen=True)

    value: str

    @field_validator("value")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        cleaned = re.sub(r"[\s\-\(\)]", "", value)
        if not re.match(r"^\+?\d{7,15}$", cleaned):
            raise ValueError(f"Invalid phone number: {value}")
        return cleaned

    def __str__(self) -> str:
        return self.value

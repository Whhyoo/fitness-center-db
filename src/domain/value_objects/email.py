from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict, field_validator


class Email(BaseModel):
    model_config = ConfigDict(frozen=True)

    value: str

    @field_validator("value")
    @classmethod
    def validate_email(cls, value: str) -> str:
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(pattern, value):
            raise ValueError(f"Invalid email address: {value}")
        return value.lower()

    def __str__(self) -> str:
        return self.value

from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

from app.models import EmployeeStatus


class EmployeeBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    department: str = Field(..., min_length=2, max_length=100)
    salary: float = Field(..., gt=0, le=10_000_000)
    status: EmployeeStatus = EmployeeStatus.ACTIVE

    @field_validator("name", "department")
    @classmethod
    def strip_and_check_not_blank(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("must contain at least 2 non-space characters")
        return v


class EmployeeCreate(EmployeeBase):
    """Payload for creating an employee."""


class EmployeeUpdate(BaseModel):
    """All fields optional so the client can update only what changed (PATCH-style)."""

    name: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[EmailStr] = None
    department: Optional[str] = Field(None, min_length=2, max_length=100)
    salary: Optional[float] = Field(None, gt=0, le=10_000_000)
    status: Optional[EmployeeStatus] = None

    @field_validator("name", "department")
    @classmethod
    def strip_and_check_not_blank(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        if len(v) < 2:
            raise ValueError("must contain at least 2 non-space characters")
        return v

    @model_validator(mode="after")
    def reject_explicit_nulls(self):
        # Client may omit a field, but cannot explicitly send null for it
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"'{field}' cannot be null")
        return self


class EmployeeResponse(EmployeeBase):
    """What the API returns. Includes the DB-generated id."""

    id: int
    model_config = ConfigDict(from_attributes=True)
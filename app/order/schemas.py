from typing import Dict, List, Optional
from pydantic import BaseModel, validator

ATTRIBUTION_KEYS = (
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "gclid", "gbraid", "wbraid", "landing_page",
)


class CreateOrder(BaseModel):
    name: str
    delivery_type: str
    city: str
    department_number: str
    phone_number: str
    privacy_policy_accepted: bool
    attribution: Optional[Dict[str, str]] = None

    @validator("attribution")
    def clean_attribution(cls, v):
        """Keep only known marketing keys, with bounded length; empty -> None."""
        if not v:
            return None
        cleaned = {k: str(v[k])[:300] for k in ATTRIBUTION_KEYS if v.get(k)}
        return cleaned or None

    @validator("privacy_policy_accepted")
    def must_accept_privacy_policy(cls, v):
        if not v:
            raise ValueError("Необхідно надати згоду на обробку персональних даних")
        return v

    class Config:
        validate_assignment = True


class DeliveryType(BaseModel):
    delivery_types: List[str] = ["Нова Пошта", "Укрпошта"]
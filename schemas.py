from pydantic import BaseModel, Field, field_validator
from typing import Optional

class TravelRequest(BaseModel):
    origin: str = Field(description="Journey starting city or area")
    destination: str = Field(description="Journey destination city or area")
    travel_date: Optional[str] = Field(default=None, description="Date in YYYY-MM-DD format")
    departure_after: Optional[str] = Field(default=None, description="Earliest departure time HH:MM")
    arrive_before: Optional[str] = Field(default=None, description="Latest acceptable arrival time HH:MM")
    max_walking_minutes: int = Field(default=10, ge=0, le=60)
    max_detour_minutes: int = Field(default=15, ge=0, le=180)
    min_seats: int = Field(default=1, ge=1, le=8)
    preferences: list[str] = Field(default_factory=list)

    @field_validator("origin", "destination")
    @classmethod
    def non_empty_places(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Origin and destination cannot be empty.")
        return value

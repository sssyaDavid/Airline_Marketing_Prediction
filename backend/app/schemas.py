"""Pydantic schemas for API request/response."""
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    year: Optional[float] = None
    quarter: Optional[float] = None
    route_distance: Optional[float] = Field(None, alias="nsmiles")
    passengers: Optional[float] = None
    number_of_carriers: Optional[float] = None
    hhi: Optional[float] = None
    effective_competitors: Optional[float] = None
    origin_cur_fare: Optional[float] = None
    origin_cur_passengers: Optional[float] = None
    origin_markets: Optional[float] = None
    dest_cur_fare: Optional[float] = None
    dest_cur_passengers: Optional[float] = None
    dest_markets: Optional[float] = None

    class Config:
        populate_by_name = True

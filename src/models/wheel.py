from pydantic import BaseModel
from typing import Optional

class Wheel(BaseModel):
    name: str
    brand: str
    model: str
    diameter: int
    width: int
    et: Optional[int] = None
    dia: Optional[float] = None
    pcd: Optional[str] = None

class WheelCreate(Wheel):
    pass

class WheelOut(Wheel):
    id: int

class WheelUpdate(BaseModel):
    name: Optional[str] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    diameter: Optional[int] = None
    width: Optional[int] = None
    et: Optional[int] = None
    dia: Optional[float] = None
    pcd: Optional[str] = None
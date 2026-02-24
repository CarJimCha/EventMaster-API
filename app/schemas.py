from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from pydantic import Field


# -------------------------
# RECINTOS
# -------------------------

class RecintoBase(BaseModel):
    nombre: str
    ciudad: str
    capacidad: int


class RecintoCreate(RecintoBase):
    pass


class RecintoUpdate(BaseModel):
    nombre: Optional[str] = None
    ciudad: Optional[str] = None
    capacidad: Optional[int] = None


class RecintoRead(RecintoBase):
    id: int

    class Config:
        from_attributes = True


# -------------------------
# EVENTOS
# -------------------------

class EventoBase(BaseModel):
    nombre: str
    fecha: datetime
    precio: float = Field(..., ge=0)  # no puede ser negativo
    recinto_id: int


class EventoCreate(EventoBase):
    pass


class EventoRead(BaseModel):
    id: int
    nombre: str
    fecha: datetime
    precio: float
    tickets_vendidos: int
    recinto_id: int

    class Config:
        from_attributes = True


class CompraTickets(BaseModel):
    cantidad: int = Field(..., gt=0)
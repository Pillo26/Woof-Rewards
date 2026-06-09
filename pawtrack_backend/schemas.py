from pydantic import BaseModel
from typing import Optional
from datetime import datetime
# --- ESQUEMAS PARA USUARIO (HU-01) ---

class UsuarioBase(BaseModel):
    nombre: str
    correo: str

class UsuarioCreate(UsuarioBase):
    contrasena: str  # Viaja en el request, pero nunca en el response

class UsuarioResponse(UsuarioBase):
    id: int

    class Config:
        from_attributes = True  # Permite a Pydantic leer directamente el objeto de SQLAlchemy

# --- ESQUEMAS PARA PERRO (HU-05) ---

class PerroBase(BaseModel):
    nombre: str
    raza: Optional[str] = None
    edad: Optional[int] = None
    peso: Optional[float] = None
    foto_url: Optional[str] = None

class PerroCreate(PerroBase):
    pass

class PerroResponse(PerroBase):
    id: int
    puntos_gamificacion: int
    dueno_id: int

    class Config:
        from_attributes = True


from datetime import datetime

# --- ESQUEMAS PARA PASEOS Y GPS (HU-03) ---

class CoordenadaBase(BaseModel):
    latitud: float
    longitud: float

class CoordenadaCreate(CoordenadaBase):
    pass

class CoordenadaResponse(CoordenadaBase):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True

class PaseoBase(BaseModel):
    perro_id: int

class PaseoCreate(PaseoBase):
    pass

class PaseoResponse(PaseoBase):
    id: int
    distancia_total: float
    fecha_inicio: datetime
    fecha_fin: Optional[datetime] = None

    class Config:
        from_attributes = True
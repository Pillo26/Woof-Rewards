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

class RecordatorioBase(BaseModel):
    tipo: str
    titulo: str
    descripcion: Optional[str] = None
    fecha_hora: datetime

class RecordatorioCreate(RecordatorioBase):
    pass

class RecordatorioResponse(RecordatorioBase):
    id: int
    perro_id: int
    completado: bool

    class Config:
        from_attributes = True

class RutaFavoritaCreate(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    paseo_origen_id: Optional[int] = None

class CalendarioSincroResponse(BaseModel):
    title: str
    description: str
    startDate: datetime
    allDay: bool

    class Config:
        from_attributes = True

# En pawtrack_backend/schemas.py

class PaseoCreate(BaseModel):
    perro_id: int
    
    responsable_nombre: Optional[str] = "Dueño"  # HU-09: Nombre del roomie o paseador
    registrado_por_tercero: Optional[bool] = False # HU-09: Flag operativa
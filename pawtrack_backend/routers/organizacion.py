from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import crud, schemas
from database import get_db

router = APIRouter(
    prefix="/organizacion",
    tags=["Módulo de Organización y Agenda"]
)

@router.post("/perros/{perro_id}/recordatorios", response_model=schemas.RecordatorioResponse, status_code=status.HTTP_201_CREATED)
def agendar_actividad(perro_id: int, recordatorio: schemas.RecordatorioCreate, db: Session = Depends(get_db)):
    """
    HU-06: Endpoint para registrar recordatorios inteligentes (alimentación, vacunas, etc.).
    """
    return crud.create_perro_recordatorio(db=db, recordatorio=recordatorio, perro_id=perro_id)

@router.get("/perros/{perro_id}/calendario", response_model=List[schemas.RecordatorioResponse])
def ver_calendario(perro_id: int, db: Session = Depends(get_db)):
    """
    HU-07: Retorna los eventos cronológicos para renderizar vistas mensuales/semanales.
    """
    return crud.get_recordatorios_by_perro(db=db, perro_id=perro_id)

@router.get("/perros/{perro_id}/sincronizar", response_model=List[schemas.CalendarioSincroResponse])
def exportar_eventos_calendario_nativo(perro_id: int, db: Session = Depends(get_db)):
    """
    HU-10: Provee un formato plano y estandarizado (iCal / ISO) optimizado 
    para que los canales nativos de iOS/Android sincronicen la agenda del dispositivo.
    """
    eventos = crud.get_recordatorios_by_perro(db=db, perro_id=perro_id)
    
    # Mapeo rápido al esquema que espera el SDK móvil para no complicar el parseo en el cliente
    payload_sincro = []
    for ev in eventos:
        payload_sincro.append({
            "title": f"🐾 WoofRewards: {ev.titulo}",
            "description": ev.descripcion or f"Recordatorio de tipo {ev.tipo}",
            "startDate": ev.fecha_hora,
            "allDay": False
        })
    return payload_sincro
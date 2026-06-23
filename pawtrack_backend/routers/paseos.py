from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List 
import crud, schemas
from database import SessionLocal

router = APIRouter(
    prefix="/paseos",
    tags=["Paseos y GPS"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/iniciar/{perro_id}", response_model=schemas.PaseoResponse)
def iniciar_nuevo_paseo(perro_id: int, db: Session = Depends(get_db)):
    return crud.iniciar_paseo(db=db, perro_id=perro_id)

@router.post("/{paseo_id}/coordenada", response_model=schemas.CoordenadaResponse)
def recibir_coordenada(paseo_id: int, coordenada: schemas.CoordenadaCreate, db: Session = Depends(get_db)):
    db_coord = crud.agregar_coordenada(db=db, paseo_id=paseo_id, coordenada=coordenada)
    if not db_coord:
        raise HTTPException(status_code=404, detail="Paseo no encontrado")
    return db_coord

@router.put("/finalizar/{paseo_id}", response_model=schemas.PaseoResponse)
def terminar_paseo(paseo_id: int, db: Session = Depends(get_db)):
    db_paseo = crud.finalizar_paseo(db=db, paseo_id=paseo_id)
    if not db_paseo:
        raise HTTPException(status_code=404, detail="Paseo no encontrado")
    return db_paseo

@router.get("/historial/{perro_id}", response_model=List[schemas.PaseoResponse])
def obtener_historial_de_paseos(perro_id: int, db: Session = Depends(get_db)):
    """
    Endpoint para consultar las caminatas pasadas de una mascota.
    Si el perro no tiene paseos, devolverá una lista vacía [], 
    cumpliendo con el DoD de manejar el escenario sin registros.
    """
    historial = crud.get_historial_paseos_perro(db=db, perro_id=perro_id)
    return historial

@router.post("/rutas-favoritas", response_model=schemas.RutaFavoritaResponse)
def guardar_ruta_favorita(ruta: schemas.RutaFavoritaCreate, db: Session = Depends(get_db)):
    return crud.create_ruta_favorita(db=db, ruta=ruta)

@router.get("/rutas-favoritas/{ruta_id}/coordenadas")
def obtener_coordenadas_de_ruta(ruta_id: int, db: Session = Depends(get_db)):
    """
    HU-08: Recupera el set de coordenadas secuenciales de una ruta favorita 
    para que el frontend pueda renderizar el trazado histórico en el mapa.
    """
    ruta = db.query(models.RutaFavorita).filter(models.RutaFavorita.id == ruta_id).first()
    if not ruta:
        raise HTTPException(status_code=404, detail="Ruta favorita no encontrada")
    
    # Si guardaste las coordenadas en una tabla relacional vinculada al paseo_id:
    coordenadas = db.query(models.Coordenada).filter(models.Coordenada.paseo_id == ruta.paseo_origen_id).all()
    return coordenadas
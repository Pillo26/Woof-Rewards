from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from sqlalchemy.orm import Session
from typing import List
import crud, schemas
from database import SessionLocal
import shutil
import os

router = APIRouter(
    prefix="/perros",
    tags=["Perros"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{dueno_id}", response_model=schemas.PerroResponse)
def registrar_perro(dueno_id: int, perro: schemas.PerroCreate, db: Session = Depends(get_db)):
    # Aquí podríamos agregar una validación para revisar si el dueño existe primero, 
    # pero para mantener el MVP ágil, pasamos directo a la creación.
    return crud.crear_perro(db=db, perro=perro, dueno_id=dueno_id)

@router.get("/{dueno_id}", response_model=List[schemas.PerroResponse])
def obtener_perros(dueno_id: int, db: Session = Depends(get_db)):
    perros = crud.get_perros_por_dueno(db=db, dueno_id=dueno_id)
    if not perros:
        raise HTTPException(status_code=404, detail="Este usuario aún no tiene perros registrados")
    return perros

@router.post("/{perro_id}/foto", response_model=schemas.PerroResponse)
def subir_foto_perro(perro_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Recibe la imagen desde la app móvil, la guarda en la carpeta local
    y actualiza el perfil del perro con la URL.
    """
    # 1. Validamos que el perro exista
    perro = db.query(models.Perro).filter(models.Perro.id == perro_id).first()
    if not perro:
        raise HTTPException(status_code=404, detail="Perro no encontrado")

    # 2. Generamos una ruta segura para guardar el archivo
    # Usamos el ID del perro en el nombre para evitar que se sobrescriban por accidente
    file_extension = file.filename.split(".")[-1]
    file_name = f"perro_{perro_id}.{file_extension}"
    file_path = f"static/images/{file_name}"

    # 3. Guardamos el archivo físico en el servidor
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 4. Generamos la URL pública que la app móvil consumirá
    # En local se verá como: /static/images/perro_1.jpg
    foto_url = f"/{file_path}"

    # 5. Actualizamos la base de datos
    perro_actualizado = crud.actualizar_foto_perro(db=db, perro_id=perro_id, foto_url=foto_url)
    
    return perro_actualizado
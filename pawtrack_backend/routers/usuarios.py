from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import crud, schemas
from database import SessionLocal

router = APIRouter(
    prefix="/usuarios",
    tags=["Usuarios"]
)

# Dependencia para abrir y cerrar la conexión a la base de datos por cada petición
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/registro", response_model=schemas.UsuarioResponse)
def registrar_usuario(usuario: schemas.UsuarioCreate, db: Session = Depends(get_db)):
    # Primero verificamos que el correo no exista ya
    db_usuario = crud.get_usuario_por_correo(db, correo=usuario.correo)
    if db_usuario:
        raise HTTPException(status_code=400, detail="Este correo ya está registrado en Woof Rewards")
    
    # Si no existe, lo creamos
    return crud.crear_usuario(db=db, usuario=usuario)
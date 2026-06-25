from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles 
import models
from database import engine
from routers import usuarios, perros, paseos, organizacion 
import os

# Aseguramos que la carpeta estática exista al arrancar
os.makedirs("static/images", exist_ok=True)

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Woof Rewards API - MVP",
    description="Backend para el sprint 1 de la app de bienestar canino",
    version="1.0.0"
)

# Montamos la carpeta estática para servir las imágenes
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(usuarios.router)
app.include_router(perros.router)
app.include_router(paseos.router)
app.include_router(organizacion.router)
app.include_router(salud_metas.router)

@app.get("/")
def root():
    return {"mensaje": "El servidor de Woof Rewards está funcionando correctamente"}
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import crud, schemas, models
from database import get_db
from utils.health_metrics import MotorMetasSalud
router = APIRouter(prefix="/salud-metas", tags=["Módulo de Salud, Metas y Notificaciones"])

@router.get("/perros/{perro_id}/estadisticas", response_model=schemas.EstadisticasResponse)
def consultar_estadisticas(perro_id: int, db: Session = Depends(get_db)):
    return crud.get_estadisticas_perro(db=db, perro_id=perro_id)

@router.post("/perros/{perro_id}/metas", response_model=schemas.MetaEjercicioResponse)
def configurar_meta(perro_id: int, meta: schemas.MetaEjercicioCreate, db: Session = Depends(get_db)):
    meta_db = crud.create_meta_ejercicio(db=db, meta=meta, perro_id=perro_id)
    est = crud.get_estadisticas_perro(db=db, perro_id=perro_id)
    
    # Evaluar porcentaje de avance operativo
    pct_dist = (est.distancia_semanal_km / meta_db.distancia_semanal_km * 100) if meta_db.distancia_semanal_km > 0 else 0
    pct_tiempo = (est.duracion_total_min / meta_db.tiempo_paseo_semanal_min * 100) if meta_db.tiempo_paseo_semanal_min > 0 else 0
    
    return schemas.MetaEjercicioResponse(
        id=meta_db.id,
        perro_id=meta_db.perro_id,
        distancia_semanal_km=meta_db.distancia_semanal_km,
        tiempo_paseo_semanal_min=meta_db.tiempo_paseo_semanal_min,
        porcentaje_avance_distancia=round(min(pct_dist, 100.0), 2),
        porcentaje_avance_tiempo=round(min(pct_tiempo, 100.0), 2),
        meta_alcanzada=pct_dist >= 100 or pct_tiempo >= 100
    )

@router.post("/perros/{perro_id}/medico", response_model=schemas.RegistroMedicoResponse)
def registrar_evento_medico(perro_id: int, registro: schemas.RegistroMedicoCreate, db: Session = Depends(get_db)):
    return crud.create_registro_medico(db=db, registro=registro, perro_id=perro_id)

@router.get("/perros/{perro_id}/medico", response_model=List[schemas.RegistroMedicoResponse])
def consultar_historial_medico(perro_id: int, db: Session = Depends(get_db)):
    return crud.get_historial_medico(db=db, perro_id=perro_id)

@router.post("/perros/{perro_id}/recordatorios", response_model=schemas.RecordatorioResponse)
def programar_recordatorio(perro_id: int, rec: schemas.RecordatorioCreate, db: Session = Depends(get_db)):
    return crud.create_recordatorio(db=db, recordatorio=rec, perro_id=perro_id)

# HU-10: Inyección de Mensajes Motivacionales Dinámicos
@router.get("/perros/{perro_id}/finalizar-paseo/{paseo_id}", response_model=schemas.FinPaseoResponse)
def disparar_evento_fin_paseo(perro_id: int, paseo_id: int, db: Session = Depends(get_db)):
    mensajes = [
        "¡Excelente caminata! Tu perro está más saludable hoy. 🐾",
        "Misión cumplida. ¡Gran constancia la de ambos! ✨",
        "Cada paso cuenta para fortalecer su vínculo. ¡Sigan así! ❤️",
        "¡Un paseo fantástico! Tu mejor amigo te lo agradece. 🦴"
    ]
    
    est = crud.get_estadisticas_perro(db=db, perro_id=perro_id)
    meta_activa = db.query(models.MetaEjercicio).filter(models.MetaEjercicio.perro_id == perro_id, models.MetaEjercicio.activa == True).first()
    
    alerta_meta = None
    if meta_activa and est.distancia_semanal_km >= meta_activa.distancia_semanal_km:
        alerta_meta = "¡Felicidades! Se ha alcanzado la meta de distancia semanal elegida. 🏆"
        
    return schemas.FinPaseoResponse(
        paseo_id=paseo_id,
        mensaje_motivacional=random.choice(mensajes),
        meta_notificacion=alerta_meta
    )

@router.post("/perros/{perro_id}/metas", response_model=schemas.MetaEjercicioResponse)
def configurar_meta(perro_id: int, meta: schemas.MetaEjercicioCreate, db: Session = Depends(get_db)):
    meta_db = crud.create_meta_ejercicio(db=db, meta=meta, perro_id=perro_id)
    est = crud.get_estadisticas_perro(db=db, perro_id=perro_id)
    
    # 🔥 AHORA USAMOS EL MOTOR CENTRALIZADO
    pct_dist = MotorMetasSalud.calcular_porcentaje_avance(est.distancia_semanal_km, meta_db.distancia_semanal_km)
    pct_tiempo = MotorMetasSalud.calcular_porcentaje_avance(est.duracion_total_min, meta_db.tiempo_paseo_semanal_min)
    
    evaluacion = MotorMetasSalud.evaluar_estado_meta(
        distancia_actual=est.distancia_semanal_km, distancia_meta=meta_db.distancia_semanal_km,
        tiempo_actual=est.duracion_total_min, tiempo_meta=meta_db.tiempo_paseo_semanal_min
    )
    
    return schemas.MetaEjercicioResponse(
        id=meta_db.id,
        perro_id=meta_db.perro_id,
        distancia_semanal_km=meta_db.distancia_semanal_km,
        tiempo_paseo_semanal_min=meta_db.tiempo_paseo_semanal_min,
        porcentaje_avance_distancia=pct_dist,
        porcentaje_avance_tiempo=pct_tiempo,
        meta_alcanzada=evaluacion["meta_alcanzada"]
    )
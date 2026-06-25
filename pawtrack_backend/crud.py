from sqlalchemy.orm import Session
import models, schemas
import datetime
from utils.gps_calc import calcular_distancia 

def get_usuario_por_correo(db: Session, correo: str):
    """Busca un usuario por su correo para evitar duplicados."""
    return db.query(models.Usuario).filter(models.Usuario.correo == correo).first()

def crear_usuario(db: Session, usuario: schemas.UsuarioCreate):
    """Crea un nuevo usuario en la base de datos."""
    # En un entorno de producción real, aquí usaríamos una librería como passlib para encriptar.
    # Para mantener este MVP ágil y con pocas dependencias, haremos un hash simulado.
    fake_hashed_password = usuario.contrasena + "notreallyhashed"
    
    db_usuario = models.Usuario(
        nombre=usuario.nombre, 
        correo=usuario.correo, 
        contrasena_hash=fake_hashed_password
    )
    db.add(db_usuario)
    db.commit()
    db.refresh(db_usuario)
    return db_usuario


def crear_perro(db: Session, perro: schemas.PerroCreate, dueno_id: int):
    """Registra un nuevo perro vinculado a un dueño."""
    # Desempaquetamos el diccionario del schema y le inyectamos el ID del dueño
    db_perro = models.Perro(**perro.model_dump(), dueno_id=dueno_id)
    db.add(db_perro)
    db.commit()
    db.refresh(db_perro)
    return db_perro

def get_perros_por_dueno(db: Session, dueno_id: int):
    """Obtiene la lista de perros de un usuario específico."""
    return db.query(models.Perro).filter(models.Perro.dueno_id == dueno_id).all()

def iniciar_paseo(db: Session, perro_id: int):
    """Crea un nuevo registro de paseo en la base de datos."""
    db_paseo = models.Paseo(perro_id=perro_id)
    db.add(db_paseo)
    db.commit()
    db.refresh(db_paseo)
    return db_paseo

def agregar_coordenada(db: Session, paseo_id: int, coordenada: schemas.CoordenadaCreate):
    """Guarda un punto GPS y actualiza la distancia total del paseo."""
    # 1. Buscamos el paseo activo
    db_paseo = db.query(models.Paseo).filter(models.Paseo.id == paseo_id).first()
    if not db_paseo:
        return None

    # 2. Buscamos el último punto registrado para este paseo para poder calcular la distancia
    ultima_coord = db.query(models.Coordenada).filter(
        models.Coordenada.paseo_id == paseo_id
    ).order_by(models.Coordenada.timestamp.desc()).first()

    # 3. Guardamos el nuevo punto GPS
    db_coord = models.Coordenada(**coordenada.model_dump(), paseo_id=paseo_id)
    db.add(db_coord)

    # 4. Si existe un punto anterior, calculamos la distancia y la sumamos al total
    if ultima_coord:
        distancia_extra = calcular_distancia(
            ultima_coord.latitud, ultima_coord.longitud,
            coordenada.latitud, coordenada.longitud
        )
        db_paseo.distancia_total += distancia_extra

    db.commit()
    db.refresh(db_coord)
    return db_coord

def finalizar_paseo(db: Session, paseo_id: int):
    """Marca la hora de fin de un paseo."""
    db_paseo = db.query(models.Paseo).filter(models.Paseo.id == paseo_id).first()
    if db_paseo:
        # datetime.datetime.utcnow() es estándar para servidores, luego el frontend lo ajusta a la zona horaria local
        db_paseo.fecha_fin = datetime.datetime.utcnow() 
        db.commit()
        db.refresh(db_paseo)
    return db_paseo


def get_historial_paseos_perro(db: Session, perro_id: int):
    """
    Obtiene todos los paseos registrados de un perro específico,
    ordenados del más reciente al más antiguo.
    """
    return db.query(models.Paseo)\
             .filter(models.Paseo.perro_id == perro_id)\
             .order_by(models.Paseo.fecha_inicio.desc())\
             .all()

def actualizar_foto_perro(db: Session, perro_id: int, foto_url: str):
    """Actualiza la URL de la fotografía en el perfil del perro."""
    db_perro = db.query(models.Perro).filter(models.Perro.id == perro_id).first()
    if db_perro:
        db_perro.foto_url = foto_url
        db.commit()
        db.refresh(db_perro)
    return db_perro


# HU-06: Computación Analítica de Rendimiento Físico
def get_estadisticas_perro(db: Session, perro_id: int) -> schemas.EstadisticasResponse:
    ahora = datetime.utcnow()
    hace_7_dias = ahora - timedelta(days=7)
    hace_30_dias = ahora - timedelta(days=30)
    
    paseos_30 = db.query(models.Paseo).filter(
        models.Paseo.perro_id == perro_id,
        models.Paseo.fecha_creacion >= hace_30_dias
    ).all()
    
    dist_sem = sum(p.distancia_metros for p in paseos_30 if p.fecha_creacion >= hace_7_dias) / 1000.0
    dist_mes = sum(p.distancia_metros for p in paseos_30) / 1000.0
    duracion_total = sum(p.duracion_segundos for p in paseos_30) / 60.0
    
    # Promedio diario basado en los días activos registrados
    promedio_diario = (duracion_total / len(paseos_30)) if paseos_30 else 0.0
    
    return schemas.EstadisticasResponse(
        distancia_semanal_km=round(dist_sem, 2),
        distancia_mensual_km=round(dist_mes, 2),
        duracion_total_min=round(duracion_total, 2),
        promedio_diario_min=round(promedio_diario, 2)
    )

# HU-07: Lógica de Metas Colectivas
def create_meta_ejercicio(db: Session, meta: schemas.MetaEjercicioCreate, perro_id: int):
    # Desactivar metas viejas para mantener consistencia
    db.query(models.MetaEjercicio).filter(models.MetaEjercicio.perro_id == perro_id).update({"activa": False})
    
    db_meta = models.MetaEjercicio(**meta.model_dump(), perro_id=perro_id, activa=True)
    db.add(db_meta)
    db.commit()
    db.refresh(db_meta)
    return db_meta

# HU-08: Gestión Médica Veterinaria
def create_registro_medico(db: Session, registro: schemas.RegistroMedicoCreate, perro_id: int):
    db_registro = models.RegistroMedico(**registro.model_dump(), perro_id=perro_id)
    db.add(db_registro)
    db.commit()
    db.refresh(db_registro)
    return db_registro

def get_historial_medico(db: Session, perro_id: int):
    return db.query(models.RegistroMedico).filter(models.RegistroMedico.perro_id == perro_id).order_by(models.RegistroMedico.fecha_evento.desc()).all()

# HU-09: CRUD de Recordatorios
def create_recordatorio(db: Session, recordatorio: schemas.RecordatorioCreate, perro_id: int):
    db_rec = models.Recordatorio(**recordatorio.model_dump(), perro_id=perro_id)
    db.add(db_rec)
    db.commit()
    db.refresh(db_rec)
    return db_rec



# =====
# ==========================================

def create_perro_recordatorio(db: Session, recordatorio: schemas.RecordatorioCreate, perro_id: int):
    """
    Crea un recordatorio específico para una mascota (vacunas, paseos, comida, etc.).
    """
    db_recordatorio = models.Recordatorio(
        **recordatorio.model_dump(),
        perro_id=perro_id,
        completado=False
    )
    db.add(db_recordatorio)
    db.commit()
    db.refresh(db_recordatorio)
    return db_recordatorio

def get_recordatorios_by_perro(db: Session, perro_id: int):
    """
    Recupera la agenda completa de la mascota ordenada cronológicamente.
    Soporta la vista semanal/mensual del calendario en el Frontend.
    """
    return db.query(models.Recordatorio)\
             .filter(models.Recordatorio.perro_id == perro_id)\
             .order_by(models.Recordatorio.fecha_hora.asc())\
             .all()

# ==========================================
# 
# ==========================================

def create_ruta_favorita(db: Session, ruta: schemas.RutaFavoritaCreate, usuario_id: int):
    """
    Guarda una ruta frecuente a partir de un paseo previo exitoso.
    """
    db_ruta = models.RutaFavorita(
        nombre=ruta.nombre,
        descripcion=ruta.descripcion,
        paseo_origen_id=ruta.paseo_origen_id,
        usuario_id=usuario_id
    )
    db.add(db_ruta)
    db.commit()
    db.refresh(db_ruta)
    return db_ruta

def get_rutas_favoritas_by_usuario(db: Session, usuario_id: int):
    return db.query(models.RutaFavorita).filter(models.RutaFavorita.usuario_id == usuario_id).all()

# ==========================================

# ==========================================

def registrar_paseo_completo(
    db: Session, 
    perro_id: int, 
    usuario_id: int, 
    distancia: float, 
    duracion: int, 
    responsable: str = "Dueño", 
    es_tercero: bool = False
):
    """
    Inserta un paseo finalizado. Modificado para soportar el Modo Paseador
    almacenando quién ejecutó físicamente la actividad.
    """
    db_paseo = models.Paseo(
        perro_id=perro_id,
        usuario_id=usuario_id,
        distancia_metros=distancia,
        duracion_segundos=duracion,
        fecha_creacion=datetime.utcnow(),
        responsable_nombre=responsable,          # Nombre de quien paseó
        registrado_por_tercero=es_tercero       # True si fue el paseador o roomie
    )
    db.add(db_paseo)
    db.commit()
    db.refresh(db_paseo)
    return db_paseo
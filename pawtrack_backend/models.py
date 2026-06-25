from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import DateTime
import datetime

Base = declarative_base()

class Usuario(Base):
    __tablename__ = 'usuarios'

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    correo = Column(String, unique=True, index=True, nullable=False)
    contrasena_hash = Column(String, nullable=False) # Guardamos el hash, no la contraseña en texto plano
    
    # Relación: Un usuario puede tener registrados varios perros
    perros = relationship("Perro", back_populates="dueno")
    
    # Aquí después ligaremos el historial de paseos
    # paseos = relationship("Paseo", back_populates="dueno")

class Perro(Base):
    __tablename__ = 'perros'

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    raza = Column(String)
    edad = Column(Integer)
    peso = Column(Float)
    foto_url = Column(String) # URL donde se almacene la imagen
    puntos_gamificacion = Column(Integer, default=0) 
    
    dueno_id = Column(Integer, ForeignKey('usuarios.id'))
    dueno = relationship("Usuario", back_populates="perros")

# paseos = relationship("Paseo", back_populates="perro")

class Paseo(Base):
    __tablename__ = 'paseos'

    id = Column(Integer, primary_key=True, index=True)
    distancia_total = Column(Float, default=0.0) # Se guardará en metros
    fecha_inicio = Column(DateTime, default=datetime.datetime.utcnow)
    fecha_fin = Column(DateTime, nullable=True)
    
    perro_id = Column(Integer, ForeignKey('perros.id'))
    perro = relationship("Perro", back_populates="paseos")
    
    # Relación con todos los puntos GPS de este paseo
    coordenadas = relationship("Coordenada", back_populates="paseo")

class Coordenada(Base):
    __tablename__ = 'coordenadas'

    id = Column(Integer, primary_key=True, index=True)
    latitud = Column(Float, nullable=False)
    longitud = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    
    paseo_id = Column(Integer, ForeignKey('paseos.id'))
    paseo = relationship("Paseo", back_populates="coordenadas")

class Recordatorio(Base):
    __tablename__ = "recordatorios"

    id = Column(Integer, primary_key=True, index=True)
    perro_id = Column(Integer, ForeignKey("perros.id", ondelete="CASCADE"))
    tipo = Column(String)  # "vacuna", "paseo", "alimentacion", "veterinario"
    titulo = Column(String)
    descripcion = Column(String, nullable=True)
    fecha_hora = Column(DateTime)
    completado = Column(Boolean, default=False)

    perro = relationship("Perro", back_populates="recordatorios")

class RutaFavorita(Base):
    __tablename__ = "rutas_favoritas"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"))
    nombre = Column(String)  # Ej. "Ruta Parque Central"
    descripcion = Column(String, nullable=True)
    # Aquí puedes guardar un string JSON con las coordenadas clave o enlazar a un paseo_id
    paseo_origen_id = Column(Integer, ForeignKey("paseos.id"), nullable=True)

class MetaEjercicio(Base):
    __tablename__ = "metas_ejercicio"

    id = Column(Integer, primary_key=True, index=True)
    perro_id = Column(Integer, ForeignKey("perros.id", ondelete="CASCADE"))
    distancia_semanal_km = Column(Float, nullable=False)
    tiempo_paseo_semanal_min = Column(Float, nullable=False)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    activa = Column(Boolean, default=True)

    perro = relationship("Perro", back_populates="metas")

class RegistroMedico(Base):
    __tablename__ = "registros_medicos"

    id = Column(Integer, primary_key=True, index=True)
    perro_id = Column(Integer, ForeignKey("perros.id", ondelete="CASCADE"))
    tipo_registro = Column(String, nullable=False)  # "vacuna_aplicada", "vacuna_proxima", "observacion_medica"
    titulo = Column(String, nullable=False)          # Ej: "Quintuple Canina" o "Control de peso"
    detalles = Column(String, nullable=True)
    fecha_evento = Column(DateTime, nullable=False)   # Cuándo se aplicó o cuándo le toca
    fecha_registro = Column(DateTime, default=datetime.utcnow)

    perro = relationship("Perro", back_populates="historial_medico")

class Recordatorio(Base):
    __tablename__ = "recordatorios"

    id = Column(Integer, primary_key=True, index=True)
    perro_id = Column(Integer, ForeignKey("perros.id", ondelete="CASCADE"))
    registro_medico_id = Column(Integer, ForeignKey("registros_medicos.id", ondelete="SET NULL"), nullable=True)
    titulo = Column(String, nullable=False)
    fecha_notificacion = Column(DateTime, nullable=False)
    enviado = Column(Boolean, default=False)

    perro = relationship("Perro", back_populates="recordatorios")
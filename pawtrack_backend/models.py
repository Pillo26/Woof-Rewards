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

# --- Agrega esto a tu clase Perro existente ---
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
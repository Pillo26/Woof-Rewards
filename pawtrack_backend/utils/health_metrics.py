from datetime import datetime
from typing import Dict, Any

class MotorMetasSalud:
    @staticmethod
    def calcular_porcentaje_avance(actual: float, objetivo: float) -> float:
        """
        Calcula el porcentaje de progreso asegurando un límite máximo del 100%
        y previniendo divisiones entre cero si la meta no se configuró.
        """
        if objetivo <= 0:
            return 0.0
        pct = (actual / objetivo) * 100.0
        return round(min(pct, 100.0), 2)

    @staticmethod
    def evaluar_estado_meta(distancia_actual: float, distancia_meta: float, 
                            tiempo_actual: float, tiempo_meta: float) -> Dict[str, Any]:
        """
        Analiza las métricas consolidadas contra los objetivos activos para 
        determinar si se disparan los triggers de cumplimiento.
        """
        alcanzo_distancia = distancia_actual >= distancia_meta if distancia_meta > 0 else False
        alcanzo_tiempo = tiempo_actual >= tiempo_meta if tiempo_meta > 0 else False
        
        meta_alcanzada = alcanzo_distancia or alcanzo_tiempo
        
        # Determinar el mensaje de notificación específico para el DoD
        alerta_notificacion = None
        if meta_alcanzada:
            alerta_notificacion = "¡Felicidades! Se ha alcanzado la meta de actividad física semanal seleccionada. 🏆"
            
        return {
            "meta_alcanzada": meta_alcanzada,
            "alerta_notificacion": alerta_notificacion
        }

    @staticmethod
    def obtener_recomendacion_ejercicio(raza: str) -> Dict[str, Any]:
        """
        Lógica predictiva auxiliar que define los rangos ideales de ejercicio diario 
        en minutos dependiendo de la carga física natural de la raza de la mascota.
        """
        # Normalizamos la entrada para mitigar errores de captura
        raza_normalizada = raza.lower().strip()
        
        razas_alta_energia = ["pastor alemán", "husky", "border collie", "golden retriever", "labrador"]
        razas_baja_energia = ["pug", "chihuahua", "bulldog", "shih tzu"]
        
        if any(r in raza_normalizada for r in razas_alta_energia):
            return {"rango_ideal_min": 60, "intensidad": "Alta", "nota": "Requiere caminatas largas y estimulación."}
        elif any(r in raza_normalizada for r in razas_baja_energia):
            return {"rango_ideal_min": 20, "intensidad": "Baja", "nota": "Paseos cortos para cuidar sus articulaciones y respiración."}
        else:
            return {"rango_ideal_min": 40, "intensidad": "Moderada", "nota": "Rango estándar ideal para mantenimiento físico."}
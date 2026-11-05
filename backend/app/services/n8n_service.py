import os
import requests
from typing import Dict, Any, Optional
from app.config import settings
from app.utils.logger import logger

class N8NUnavailableException(Exception):
    """Lanzada cuando el servidor n8n no responde o no está accesible."""
    pass

class N8NExecutionException(Exception):
    """Lanzada cuando un workflow de n8n falla durante la ejecución."""
    pass

class N8NService:
    @staticmethod
    def get_base_url() -> str:
        """
        Determina la URL base de n8n verificando la resolución de nombres
        en la red Docker interna (n8n:5678) o en el host (localhost:5678).
        """
        # Prioridad 1: Variable de entorno configurada
        configured_url = os.getenv("N8N_BASE_URL", settings.N8N_BASE_URL).rstrip("/")
        
        # Probar si el host de configured_url responde
        try:
            res = requests.get(f"{configured_url}/", timeout=1.5)
            if res.status_code in (200, 401, 403, 302):
                return configured_url
        except Exception:
            pass

        # Fallback al puerto local del host para pruebas directas fuera de Docker
        fallback_url = "http://localhost:5678"
        try:
            res = requests.get(f"{fallback_url}/", timeout=1.5)
            if res.status_code in (200, 401, 403, 302):
                return fallback_url
        except Exception:
            pass

        return configured_url

    @classmethod
    def check_health(cls) -> Dict[str, Any]:
        """Comprueba disponibilidad del servidor n8n."""
        base_url = cls.get_base_url()
        try:
            res = requests.get(f"{base_url}/", timeout=3.0)
            is_ok = res.status_code in (200, 302, 401, 403)
            return {
                "available": is_ok,
                "base_url": base_url,
                "status_code": res.status_code
            }
        except Exception as e:
            return {
                "available": False,
                "base_url": base_url,
                "error": str(e)
            }

    @classmethod
    def trigger_workflow(cls, event_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Despacha un evento JML al webhook correspondiente en n8n como motor principal.
        Si n8n no está disponible, lanza N8NUnavailableException para no ocultar el fallo.
        """
        base_url = cls.get_base_url()
        webhook_map = {
            "JOINER": f"{base_url}/webhook/jml-joiner",
            "MOVER": f"{base_url}/webhook/jml-mover",
            "LEAVER": f"{base_url}/webhook/jml-leaver"
        }

        webhook_url = webhook_map.get(event_type.upper())
        if not webhook_url:
            raise ValueError(f"No existe webhook de n8n configurado para el tipo de evento: {event_type}")

        headers = {
            "Content-Type": "application/json",
            "x-jml-api-key": settings.JML_WEBHOOK_SECRET
        }

        logger.info(f"Despachando evento {event_type} hacia n8n en: {webhook_url}")

        try:
            response = requests.post(
                webhook_url,
                json=payload,
                headers=headers,
                timeout=30.0  # Timeout holgado para permitir orquestación completa
            )
        except requests.exceptions.RequestException as e:
            logger.error(f"Fallo de conexión con el motor de orquestación n8n en {webhook_url}: {str(e)}")
            raise N8NUnavailableException(
                f"El motor de automatización n8n no está disponible en '{base_url}'. "
                f"Verifique que el contenedor 'jml_n8n' esté activo y conectado a la red. Detalle: {str(e)}"
            )

        if response.status_code not in (200, 201, 202):
            error_detail = response.text
            try:
                err_json = response.json()
                error_detail = err_json.get("message", response.text)
            except Exception:
                pass

            logger.error(f"Workflow de n8n retornó código de error {response.status_code}: {error_detail}")
            raise N8NExecutionException(
                f"Fallo en ejecución de workflow n8n ({response.status_code}): {error_detail}"
            )

        try:
            result_data = response.json()
            return result_data
        except Exception:
            return {"status": "SUCCESS", "raw_response": response.text}


import google.generativeai as genai
from decouple import config
from typing import List, Dict
import json

# Configurar Gemini
genai.configure(api_key=config('GEMINI_API_KEY'))


class GeminiTutorService:
    """Servicio para interactuar con Gemini como tutor de tesis"""
    
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
    def analizar_seccion(self, tipo_seccion: str, contenido: str) -> Dict:
        """
        Analiza una sección de tesis y proporciona retroalimentación
        
        Args:
            tipo_seccion: Tipo de sección (introducción, metodología, etc.)
            contenido: Texto de la sección
            
        Returns:
            Dict con análisis y sugerencias
        """
        
        prompt = f"""Eres un tutor experto en tesis académicas. Analiza la siguiente sección de una tesis.

Tipo de sección: {tipo_seccion}

Contenido:
{contenido}

Por favor proporciona:
1. Un análisis general de la calidad de la sección (2-3 párrafos)
2. Entre 3 y 5 sugerencias específicas y accionables para mejorar
3. Aspectos positivos que el estudiante está haciendo bien
4. Prioridad de cada sugerencia (alta, media, baja)

Responde en formato JSON con la siguiente estructura:
{{
    "analisis_general": "texto del análisis",
    "aspectos_positivos": ["aspecto 1", "aspecto 2", ...],
    "sugerencias": [
        {{
            "contenido": "descripción de la sugerencia",
            "prioridad": "alta|media|baja"
        }},
        ...
    ]
}}

Asegúrate de que el JSON sea válido y esté completo."""

        try:
            response = self.model.generate_content(prompt)
            
            # Intentar parsear JSON de la respuesta
            response_text = response.text.strip()
            
            # Limpiar markdown si existe
            if response_text.startswith('```json'):
                response_text = response_text.replace('```json', '').replace('```', '').strip()
            elif response_text.startswith('```'):
                response_text = response_text.replace('```', '').strip()
            
            resultado = json.loads(response_text)
            return resultado
            
        except json.JSONDecodeError:
            # Si falla el parsing, devolver estructura básica
            return {
                "analisis_general": response.text,
                "aspectos_positivos": ["Contenido recibido correctamente"],
                "sugerencias": [
                    {
                        "contenido": "Revisa la estructura y coherencia del texto",
                        "prioridad": "media"
                    }
                ]
            }
        except Exception as e:
            raise Exception(f"Error al analizar sección: {str(e)}")
    
    def responder_consulta(self, pregunta: str, contexto_seccion: str = None) -> str:
        """
        Responde a una consulta del estudiante
        
        Args:
            pregunta: Pregunta del estudiante
            contexto_seccion: Contenido de la sección relevante (opcional)
            
        Returns:
            Respuesta del tutor
        """
        
        if contexto_seccion:
            prompt = f"""Eres un tutor experto en tesis académicas. Un estudiante te hace la siguiente consulta 
en el contexto de su trabajo.

Contexto de la sección en la que está trabajando:
{contexto_seccion[:500]}...

Pregunta del estudiante:
{pregunta}

Proporciona una respuesta clara, específica y útil que ayude al estudiante a mejorar su tesis."""
        else:
            prompt = f"""Eres un tutor experto en tesis académicas. Un estudiante te hace la siguiente consulta:

{pregunta}

Proporciona una respuesta clara, específica y útil."""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            raise Exception(f"Error al responder consulta: {str(e)}")
    
    def generar_sugerencias_especificas(self, tipo_seccion: str, contenido: str) -> List[Dict]:
        """
        Genera sugerencias específicas sin análisis completo
        
        Args:
            tipo_seccion: Tipo de sección
            contenido: Texto de la sección
            
        Returns:
            Lista de sugerencias
        """
        
        prompt = f"""Eres un tutor experto. Revisa esta sección de tipo "{tipo_seccion}" y genera 
entre 3 y 5 sugerencias muy específicas y accionables para mejorarla.

Contenido:
{contenido}

Responde SOLO con un JSON array con esta estructura:
[
    {{
        "contenido": "sugerencia específica",
        "prioridad": "alta|media|baja"
    }},
    ...
]"""

        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Limpiar markdown
            if response_text.startswith('```json'):
                response_text = response_text.replace('```json', '').replace('```', '').strip()
            elif response_text.startswith('```'):
                response_text = response_text.replace('```', '').strip()
            
            sugerencias = json.loads(response_text)
            return sugerencias
            
        except json.JSONDecodeError:
            # Respuesta por defecto si falla el parsing
            return [
                {
                    "contenido": "Revisa la coherencia y claridad del texto",
                    "prioridad": "media"
                }
            ]
        except Exception as e:
            raise Exception(f"Error al generar sugerencias: {str(e)}")
    
    def evaluar_completitud(self, tipo_seccion: str, contenido: str) -> Dict:
        """
        Evalúa si una sección está completa según estándares académicos
        
        Args:
            tipo_seccion: Tipo de sección
            contenido: Texto de la sección
            
        Returns:
            Dict con evaluación de completitud
        """
        
        prompt = f"""Evalúa si esta sección de tipo "{tipo_seccion}" está completa según estándares académicos.

Contenido:
{contenido}

Responde en JSON:
{{
    "esta_completa": true/false,
    "porcentaje_completitud": 0-100,
    "elementos_faltantes": ["elemento 1", "elemento 2", ...],
    "comentario": "breve explicación"
}}"""

        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            if response_text.startswith('```json'):
                response_text = response_text.replace('```json', '').replace('```', '').strip()
            elif response_text.startswith('```'):
                response_text = response_text.replace('```', '').strip()
            
            return json.loads(response_text)
            
        except Exception as e:
            return {
                "esta_completa": False,
                "porcentaje_completitud": 50,
                "elementos_faltantes": ["Revisar contenido"],
                "comentario": "No se pudo evaluar completamente"
            }


# Instancia singleton del servicio
gemini_service = GeminiTutorService()
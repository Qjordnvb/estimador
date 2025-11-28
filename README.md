# Estimador de Historias de Usuario con IA

Herramienta automatizada para estimar historias de usuario utilizando Google Gemini AI. Genera tareas técnicas detalladas con estimaciones de tiempo realistas a partir de criterios de aceptación.

## Características

- **Análisis con IA**: Utiliza Google Gemini 2.5-flash para análisis inteligente
- **Tareas Técnicas Detalladas**: Genera entre 4-6 tareas concretas por historia
- **Estimaciones Realistas**: Tiempos de 0.5-8 horas por tarea
- **Balance Backend/Frontend**: Identifica y asigna roles automáticamente
- **Formato Excel**: Salida compatible con plantillas de gestión de proyectos
- **Deduplicación Inteligente**: Evita tareas repetidas entre historias

## Requisitos

- Python 3.11+
- Cuenta de Google Cloud con API de Gemini habilitada
- API Key de Google Gemini

## Instalación

1. **Clonar o descargar el proyecto**

2. **Crear entorno virtual**
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

## Configuración

### 1. Obtener API Key de Google Gemini

1. Ir a [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Crear o seleccionar un proyecto
3. Generar una API Key
4. Copiar la API Key

### 2. Configurar el Script

Abrir `estimador_v3.py` y modificar la línea 19:

```python
api_key = "TU_API_KEY_AQUI"
```

### 3. Configurar Archivos de Entrada/Salida

En `estimador_v3.py` (líneas 9-11), configurar las rutas:

```python
ARCHIVO_ENTRADA = 'tu-archivo-entrada.xlsx'
ARCHIVO_PLANTILLA = 'plantilla-hu.xlsx'
ARCHIVO_SALIDA = 'plantilla_estimada_salida.xlsx'
```

### 4. Configurar Contexto Técnico del Proyecto

En `estimador_v3.py` (línea 14), describir tu proyecto:

```python
CONTEXTO_TECNICO_BASE = "Descripción de tu proyecto, stack tecnológico, etc."
```

## Estructura del Archivo de Entrada

El archivo Excel de entrada debe tener las siguientes columnas:

| Columna | Descripción | Requerido |
|---------|-------------|-----------|
| Work Item Type | Tipo: "User Stories" o "Epics" | Sí |
| Id | Identificador único de la historia | Sí |
| Title | Título de la historia de usuario | Sí |
| Description | Descripción detallada | Sí |
| Acceptance Criteria | Criterios de aceptación (pueden ser numerados) | Sí |

### Ejemplo de Criterios de Aceptación

```
1. El usuario puede ver el listado de productos
2. Los productos se muestran con imagen y precio
3. El filtrado por categoría funciona correctamente
4. La búsqueda devuelve resultados en menos de 2 segundos
```

## Uso

### Ejecución Básica

```bash
source venv/bin/activate
python estimador_v3.py
```

### Salida Esperada

```
✅ API de Gemini configurada correctamente.
✅ Contexto enriquecido con Epic: 'Nombre del Epic...'
✅ Cargadas 5 User Stories
🧠 Procesando 5 historias con PRECISIÓN TÉCNICA EXTREMA
🧠 Estimando con Precisión: 'Historia 1...'
   ✅ 5 tareas generadas
...

🎉 ESTIMACIÓN PRECISIÓN TÉCNICA COMPLETADA
   📊 5 historias procesadas
   🔧 25 tareas técnicas robustas
   ⏱️  140 horas totales estimadas
   📈 Promedio: 5.0 tareas y 28.0h por historia
   💾 Archivo: 'plantilla_estimada_salida.xlsx'
```

## Estructura del Archivo de Salida

El archivo Excel generado contiene:

| Columna | Descripción |
|---------|-------------|
| EPIC | Nombre del Epic (opcional) |
| ADO HU ID | ID de la historia de usuario |
| USER STORY | Título de la historia (solo primera fila) |
| ACCEPTANCE CRITERIA | Criterios formateados (solo primera fila) |
| ID TASK | Identificador de tarea (T-001, T-002, etc.) |
| TASK | Descripción detallada de la tarea con acciones concretas |
| ROL | Backend o Frontend |
| TIME | Horas estimadas (0.5-8) |
| QA, UT, UNCERT, DOC, MEET | Fórmulas automáticas |
| TOTAL | Cálculo total con factores de integración |

## Características Avanzadas

### Prompt Engineering

El sistema utiliza un prompt optimizado que:
- Solicita agrupación inteligente de criterios relacionados
- Limita a máximo 6 tareas por historia
- Genera títulos descriptivos (50-80 caracteres)
- Incluye acciones concretas para cada tarea
- Prohíbe detalles de implementación excesivos

### Deduplicación de Tareas

El sistema detecta y elimina tareas técnicas duplicadas usando:
- Análisis de componentes específicos (modelos, vistas, etc.)
- Comparación de palabras clave significativas
- Hash único para tareas muy diferentes

### Safety Settings

El modelo está configurado con filtros de seguridad deshabilitados para evitar bloqueos en contenido técnico.

## Archivos del Proyecto

```
estimador_hu/
├── estimador_v3.py              # Script principal
├── requirements.txt             # Dependencias del proyecto
├── plantilla-hu.xlsx            # Plantilla con fórmulas
├── estimacion-modelo.xlsx       # Ejemplo de entrada
├── buzonquejas-tada.xlsx        # Ejemplo de entrada 2
├── estimacion_ticketglass.xlsx  # Ejemplo de entrada 3
├── hucolaypola.xlsx            # Ejemplo de entrada 4
├── CLAUDE.md                    # Instrucciones para Claude Code
├── README.md                    # Este archivo
└── venv/                        # Entorno virtual (crear)
```

## Ejemplos de Tareas Generadas

### Ejemplo 1: Backend
```
[Backend] Definición de la Estructura de Contenido para Secciones Modulares (7h)

- Crear tipo de contenido principal para la página de inicio.
- Crear tipos de entidad de componente para Video Hero, Producto Destacado, etc.
- Configurar campos necesarios para cada tipo de entidad.
- Establecer relaciones de referencia entre el contenido principal y los componentes.
```

### Ejemplo 2: Frontend
```
[Frontend] Desarrollo de Animación Interactiva para Producto Destacado (5h)

- Escribir código JavaScript y CSS para activar la animación de detalle.
- Asegurar la fluidez y compatibilidad en dispositivos móviles y de escritorio.
- Vincular la animación a eventos de usuario como clic o paso del ratón.
```

## Solución de Problemas

### Error: "404 models/gemini-X.X not found"
- Verificar que la API Key sea válida
- Confirmar que el modelo `gemini-2.5-flash` esté disponible en tu región
- Intentar con `gemini-2.0-flash-exp` como alternativa

### Error: "No se generaron tareas"
- Verificar que los criterios de aceptación sean claros
- Revisar que el archivo de entrada tenga el formato correcto
- Verificar el contexto técnico del proyecto

### Tareas muy genéricas
- Mejorar el CONTEXTO_TECNICO_BASE con más detalles
- Asegurar que los criterios de aceptación sean específicos
- Revisar que la descripción de la historia sea detallada

## Mejores Prácticas

1. **Criterios de Aceptación Claros**: Escribir criterios numerados y específicos
2. **Contexto Rico**: Incluir stack tecnológico completo en CONTEXTO_TECNICO_BASE
3. **Epic Descriptivo**: Usar una Epic para dar contexto general del proyecto
4. **Historias Atómicas**: Cada historia debe ser una funcionalidad completa y autocontenida
5. **Revisión Manual**: Siempre revisar y ajustar las estimaciones generadas

## Limitaciones

- Máximo 6 tareas por historia (por diseño)
- El modelo puede variar ligeramente en cada ejecución
- Requiere conexión a internet para llamadas a la API
- Costos asociados al uso de Google Gemini API

## Licencia

Este proyecto es de código abierto. Úsalo libremente en tus proyectos.

## Soporte

Para reportar problemas o sugerencias, contacta al equipo de desarrollo o revisa el archivo CLAUDE.md para más detalles técnicos.

## Changelog

### v3.0 (Actual)
- Migración a Gemini 2.5-flash
- Prompt mejorado con precisión técnica extrema
- Deduplicación inteligente de tareas
- Balance Backend/Frontend automático
- Validación de títulos descriptivos (50+ caracteres)
- Soporte para safety settings configurables

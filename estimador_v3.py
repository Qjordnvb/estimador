import pandas as pd
import openpyxl
import google.generativeai as genai
import json
import shutil
import re

# --- ARCHIVOS ---
ARCHIVO_ENTRADA = "estimacion-modelo.xlsx"
ARCHIVO_PLANTILLA = "plantilla-hu.xlsx"
ARCHIVO_SALIDA = "plantilla_estimada_modelo.xlsx"

# --- CONFIGURACIÓN BASE ---
CONTEXTO_TECNICO_BASE = "Proyecto en drupal 10 para crear y actualizar secciones de una pagina existente. Se necesitan estimar, tareas de back y tareas de front"


def configurar_api():
    """Configura la API de Google Gemini."""
    api_key = "APKIKEYDEGEMINI"
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-flash")
        test_response = model.generate_content("Test: responde solo 'OK'")
        if "OK" in test_response.text:
            print("✅ API de Gemini configurada correctamente.")
            return True
        else:
            print("❌ La API responde pero no como se esperaba.")
            return False
    except Exception as e:
        print(f"❌ Error configurando API: {e}")
        return False


def extraer_contexto_de_epic(df):
    """Extrae contexto técnico adicional de la Epic."""
    try:
        epic_rows = df[df["Work Item Type"] == "Epics"]
        if len(epic_rows) == 0:
            print("ℹ️  No se encontró Epic en el archivo.")
            return CONTEXTO_TECNICO_BASE

        epic = epic_rows.iloc[0]
        epic_titulo = str(epic["Title"])
        epic_descripcion = str(epic["Description"])
        epic_criterios = str(epic["Acceptance Criteria"])

        contexto_completo = f"""
{CONTEXTO_TECNICO_BASE}

CONTEXTO ADICIONAL DEL PROYECTO:
Título: {epic_titulo}
Descripción: {epic_descripcion}
Detalles Funcionales: {epic_criterios[:800]}
        """.strip()

        print(f"✅ Contexto enriquecido con Epic: '{epic_titulo[:50]}...'")
        return contexto_completo

    except Exception as e:
        print(f"⚠️  Error extrayendo contexto de Epic: {e}")
        return CONTEXTO_TECNICO_BASE


def generar_tareas_precision(titulo, descripcion, criterios, contexto_tecnico):
    """
    Genera tareas con precisión técnica extrema y agrupación inteligente de criterios
    """
    prompt_precision = f"""
Eres un Senior Developer con 15 años de experiencia. Analiza esta historia de usuario y genera tareas TÉCNICAS ROBUSTAS Y CONCRETAS.

CONTEXTO TÉCNICO DEL PROYECTO:
{contexto_tecnico}

HISTORIA DE USUARIO:
Título: {titulo}
Descripción: {descripcion}

CRITERIOS DE ACEPTACIÓN:
{criterios}

INSTRUCCIONES CRÍTICAS:
1. Lee CADA criterio individual cuidadosamente
2. Agrupa criterios relacionados que puedan implementarse juntos en una sola tarea
3. Genera MÁXIMO 6 tareas técnicas robustas
4. Cada tarea debe tener 0,5-8 horas realistas
5. Describe acciones técnicas concretas (no genéricas)
6. IMPORTANTE: Genera tareas ESPECÍFICAS para esta historia particular, no tareas genéricas que podrían aplicar a cualquier proyecto
7. NO generes tareas como "Crear modelo User" o "Configurar Django Admin" sin especificar el propósito específico de esta historia

FORMATO DE RESPUESTA EXACTO (SIN MARKDOWN, FORMATO PLANO):

TAREA 1: [Backend] Implementación del Esquema de Multi-tenancy a Nivel de Modelo (4h)

- Crear modelo de países para gestionar la regionalización
- Asociar entidades existentes con países específicos
- Configurar migraciones para establecer datos iniciales
- Implementar validaciones de unicidad por región

TAREA 2: [Backend] Desarrollo de Middleware para Detección y Contextualización de Región (3h)

- Crear middleware para detección automática de país
- Implementar detección por URL o subdominios
- Proporcionar contexto de país a toda la aplicación
- Configurar manejo de casos sin país detectado

IMPORTANTE: COPIA EXACTAMENTE este formato. Los títulos deben ser descriptivos (50-80 caracteres) y específicos como los ejemplos mostrados.


REGLAS TÉCNICAS CRÍTICAS:
- PROHIBIDO: Especificar nombres exactos de modelos, campos, métodos, o funciones
- PROHIBIDO: Detalles como "choice field", "ForeignKey", nombres de variables
- PROHIBIDO: Código, parámetros específicos, o implementaciones técnicas detalladas
- PERMITIDO: Solo mencionar QUÉ tipo de componente (modelo, vista, formulario, admin)
- PERMITIDO: Mencionar el propósito o función general de cada componente
- EJEMPLO CORRECTO: "Crear modelos para gestionar tipos de quejas"
- EJEMPLO INCORRECTO: "Crear modelo ComplaintType con campo name para almacenar RECLAMO y QUEJA"
- Las acciones deben ser TAREAS de desarrollo, NO especificaciones técnicas
- Enfócate en OBJETIVOS, no en implementación específica
- NO GENERES TAREAS DE PRUEBAS, TESTING, QA, UNIT TESTS O DOCUMENTACIÓN
- NO USES MARKDOWN: nada de **negrita**, *cursiva*, o ```bloques```
- USA FORMATO PLANO EXACTO como el ejemplo mostrado
"""

    try:
        # Configurar modelo con safety settings menos restrictivos
        # Usar gemini-2.5-flash
        model = genai.GenerativeModel(
            "gemini-2.5-flash",
            safety_settings={
                genai.types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_HATE_SPEECH: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: genai.types.HarmBlockThreshold.BLOCK_NONE,
            },
        )
        response = model.generate_content(prompt_precision)

        # Verificar si la respuesta fue bloqueada
        if not response.parts:
            print(
                f"⚠️  Respuesta bloqueada. Finish reason: {response.candidates[0].finish_reason if response.candidates else 'Unknown'}"
            )
            # Intentar con gemini-2.5-flash como fallback
            print("🔄 Intentando con modelo gemini-2.5-flash nuevamente...")
            model_flash = genai.GenerativeModel(
                "gemini-2.5-flash",
                safety_settings={
                    genai.types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                    genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                    genai.types.HarmCategory.HARM_CATEGORY_HATE_SPEECH: genai.types.HarmBlockThreshold.BLOCK_NONE,
                    genai.types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                },
            )
            response = model_flash.generate_content(prompt_precision)

        return response.text.strip() if response.parts else None
    except Exception as e:
        print(f"❌ Error generando tareas de precisión: {e}")
        return None


def parsear_tareas_precision(texto_respuesta):
    """
    Parsea las tareas con formato de precisión técnica
    """
    if not texto_respuesta:
        return []

    tareas = []

    # Dividir por TAREA (múltiples formatos)
    bloques_tarea = re.split(r"(?:TAREA|Tarea|###\s*Tarea)\s*\d+:", texto_respuesta)

    for bloque in bloques_tarea[1:]:  # Saltar el primer elemento vacío
        try:
            lines = bloque.strip().split("\n")
            if not lines:
                continue

            # Primera línea: [Rol] Nombre (Xh)
            primera_linea = lines[0].strip()

            # Extraer rol
            rol = "Backend"
            if "[Frontend]" in primera_linea or "[frontend]" in primera_linea:
                rol = "Frontend"

            # Extraer tiempo (múltiples formatos)
            tiempo = 3  # Default

            # Buscar en primera línea (formato original)
            tiempo_match = re.search(r"\((\d+)h\)", primera_linea)
            if tiempo_match:
                tiempo = int(tiempo_match.group(1))
            else:
                # Buscar en todo el bloque (formato "Estimación: X horas")
                for line in lines:
                    if "estimación:" in line.lower():
                        tiempo_match = re.search(r"(\d+)\s*hora", line, re.IGNORECASE)
                        if tiempo_match:
                            tiempo = int(tiempo_match.group(1))
                            break

            tiempo = min(tiempo, 8)  # Máximo 8h

            # Extraer nombre de tarea (remover rol y tiempo)
            nombre_tarea = re.sub(
                r"\[Backend\]|\[Frontend\]|\[backend\]|\[frontend\]", "", primera_linea
            )
            nombre_tarea = re.sub(r"\(\d+h\)", "", nombre_tarea).strip()

            # Extraer criterios cubiertos - busqueda más robusta
            criterios_cubiertos = []
            texto_completo = " ".join(lines)

            # Buscar línea específica de criterios (varias variaciones)
            for line in lines:
                line_clean = line.strip().lower()
                if any(
                    palabra in line_clean
                    for palabra in [
                        "criterios cubiertos:",
                        "criterios:",
                        "criterios cubiertos",
                        "**criterios cubiertos**",
                    ]
                ):
                    # Limpiar la línea y extraer criterios
                    criterios_text = line.strip()
                    prefixes = [
                        "**Criterios cubiertos:**",
                        "Criterios cubiertos:",
                        "Criterios:",
                        "criterios cubiertos:",
                        "criterios:",
                        "**criterios cubiertos**",
                    ]
                    for prefix in prefixes:
                        criterios_text = criterios_text.replace(prefix, "").strip()

                    # Buscar patrones C1, C2, etc. (mayúsculas o minúsculas)
                    criterios_cubiertos = re.findall(
                        r"c\d+", criterios_text, re.IGNORECASE
                    )
                    if criterios_cubiertos:
                        break

            # Si no encontró en línea específica, buscar en todo el texto del bloque
            if not criterios_cubiertos:
                criterios_cubiertos = re.findall(r"c\d+", texto_completo, re.IGNORECASE)

            # Convertir a formato estándar y remover duplicados
            criterios_cubiertos = list(set([c.upper() for c in criterios_cubiertos]))

            # Extraer acciones concretas
            acciones = []
            en_acciones = False
            for line in lines:
                line = line.strip()
                if line.startswith("Acciones concretas:"):
                    en_acciones = True
                    continue
                elif en_acciones and line.startswith("-"):
                    accion = line[1:].strip()  # Remover el -
                    if accion:
                        acciones.append(accion)
                elif en_acciones and line and not line.startswith("-"):
                    break  # Fin de las acciones

            # Usar TODO el bloque de la tarea como la IA lo generó (título + criterios + acciones)
            bloque_completo = bloque.strip()

            # Extraer solo el nombre para validaciones, pero usar el bloque completo como descripción
            descripcion_completa = bloque_completo

            if descripcion_completa and len(descripcion_completa) > 20:
                tareas.append(
                    {
                        "task": descripcion_completa,
                        "rol": rol,
                        "time": tiempo,
                        "criterios_cubiertos": criterios_cubiertos,
                        "acciones": acciones,
                    }
                )

        except Exception as e:
            print(f"⚠️  Error parseando bloque de tarea: {e}")
            continue

    return tareas[:6]  # Máximo 6 tareas


def validar_tareas_precision(tareas, titulo):
    """Validación para tareas de precisión - menos restrictiva"""
    # Solo eliminar tareas extremadamente genéricas
    tareas_prohibidas = [
        "configurar la arquitectura",
        "diseñar el framework",
        "crear la infraestructura general",
    ]

    tareas_validas = []
    for tarea in tareas:
        task_desc = tarea.get("task", "").lower()

        # Solo eliminar tareas extremadamente genéricas (matching exacto)
        if any(prohibida in task_desc for prohibida in tareas_prohibidas):
            print(f"⚠️  Tarea eliminada (genérica): {task_desc[:50]}...")
            continue

        # Validar que el título sea descriptivo como el ejemplo (mínimo 50 chars para el título)
        titulo_tarea = task_desc.split(".")[0]  # Solo el título, antes del primer punto
        if len(titulo_tarea) < 50:
            print(f"⚠️  Tarea eliminada (título muy corto): {titulo_tarea}")
            continue

        tareas_validas.append(tarea)

    return tareas_validas


def estimar_historia_precision(titulo, descripcion, criterios, contexto_tecnico):
    """
    Estimador con precisión técnica extrema
    """
    print(f"🧠 Estimando con Precisión: '{titulo[:50]}...'")

    # Generar tareas de precisión
    respuesta_texto = generar_tareas_precision(
        titulo, descripcion, criterios, contexto_tecnico
    )
    if not respuesta_texto:
        return criterios, []

    # Parsear tareas
    tareas = parsear_tareas_precision(respuesta_texto)

    # Validar
    tareas_finales = validar_tareas_precision(tareas, titulo)

    # Mostrar información de criterios cubiertos
    total_criterios = len(
        set().union(*[t.get("criterios_cubiertos", []) for t in tareas_finales])
    )
    print(f"   ✅ {len(tareas_finales)} tareas generadas")

    return criterios, tareas_finales


def generar_clave_tarea(descripcion_tarea):
    """
    Genera una clave más específica para deduplicar solo tareas realmente idénticas
    """
    desc_lower = descripcion_tarea.lower()

    # Solo deduplicar tareas que sean EXACTAMENTE iguales en componentes clave
    # Extraer componentes muy específicos
    patrones_especificos = [
        r"crear\s+modelo\s+(\w+)\s+en\s+([\w/\.]+)",  # "crear modelo User en core/models.py"
        r"implementar\s+(\w+)\s+en\s+([\w/\.]+)",  # "implementar CountryMiddleware en core/middleware.py"
        r"configurar\s+(\w+)\s+para\s+(\w+)",  # "configurar Django Admin para Country"
        r"modificar\s+(\w+)\s+en\s+([\w/\.]+)",  # "modificar settings.py en DATABASE"
    ]

    componentes_especificos = []
    for patron in patrones_especificos:
        matches = re.findall(patron, desc_lower)
        for match in matches:
            componentes_especificos.extend(match)

    # Si encuentra componentes muy específicos, usar esos
    if componentes_especificos:
        clave = "_".join(sorted(set(componentes_especificos)))
        return clave[:60]

    # Para tareas menos específicas, ser más permisivo (no deduplicar tanto)
    # Solo usar las primeras 3 palabras significativas para permitir más variación
    palabras = [
        palabra
        for palabra in desc_lower.split()
        if len(palabra) > 4
        and palabra
        not in [
            "para",
            "desde",
            "hacia",
            "como",
            "esta",
            "este",
            "acciones",
            "concretas",
        ]
    ]

    # Solo usar las primeras 3 palabras para ser menos restrictivo
    palabras_clave = palabras[:3]

    if len(palabras_clave) < 2:  # Si tiene muy pocas palabras, no deduplicar
        return f"unique_{hash(descripcion_tarea[:50])}"

    clave = "_".join(sorted(set(palabras_clave)))
    return clave[:50]


def cargar_historias_v3(archivo):
    """Carga historias separando Epic de User Stories."""
    try:
        df = pd.read_excel(archivo)
        user_stories = df[df["Work Item Type"] == "User Stories"].copy()
        print(f"✅ Cargadas {len(user_stories)} User Stories")
        return user_stories
    except Exception as e:
        print(f"❌ Error cargando historias: {e}")
        return None


def procesar_estimaciones_precision():
    """Función principal con precisión técnica."""
    if not configurar_api():
        return

    # Cargar archivo y extraer contexto
    df_completo = pd.read_excel(ARCHIVO_ENTRADA)
    contexto_enriquecido = extraer_contexto_de_epic(df_completo)

    # Cargar User Stories
    df_historias = cargar_historias_v3(ARCHIVO_ENTRADA)
    if df_historias is None:
        return

    print(f"🧠 Procesando {len(df_historias)} historias con PRECISIÓN TÉCNICA EXTREMA")

    lista_filas_final = []
    tareas_procesadas = set()  # Para deduplicar tareas técnicas, no historias

    for idx, historia in df_historias.iterrows():

        # Estimación de precisión
        try:
            criterios_formateados, tareas_estimadas = estimar_historia_precision(
                historia["Title"],
                historia["Description"],
                historia["Acceptance Criteria"],
                contexto_enriquecido,
            )

            if not tareas_estimadas:
                print(f"⚠️  No se generaron tareas para: {historia['Title'][:50]}...")
                continue

            # Procesar tareas con deduplicación técnica
            tareas_agregadas = 0
            for i, tarea in enumerate(tareas_estimadas):
                tiempo_int = int(tarea.get("time", 3))
                tarea_descripcion = tarea.get("task", "Tarea no especificada")

                # Generar clave de deduplicación basada en componentes técnicos
                tarea_key = generar_clave_tarea(tarea_descripcion)

                # Verificar si esta tarea técnica ya fue procesada
                if tarea_key in tareas_procesadas and tarea_key.strip():
                    print(
                        f"⚠️  Tarea técnica duplicada omitida: {tarea_descripcion[:50]}..."
                    )
                    continue

                if tarea_key.strip():  # Solo agregar si la clave no está vacía
                    tareas_procesadas.add(tarea_key)

                fila_datos = {
                    "EPIC": "",
                    "ADO HU ID": historia["Id"],
                    "USER STORY": historia["Title"] if tareas_agregadas == 0 else "",
                    "ACCEPTANCE CRITERIA": (
                        criterios_formateados if tareas_agregadas == 0 else ""
                    ),
                    "OPTION": "",
                    "ID TASK": f"T-{tareas_agregadas+1:03d}",
                    "TASK": tarea_descripcion,
                    "ROL": tarea.get("rol", "Backend"),
                    "TIME": tiempo_int,
                    # Las demás columnas (QA, UT, UNCERT, DOC, MEET, POLICY ABI, INTEG. FACTOR, TOTAL)
                    # mantienen sus fórmulas originales de la plantilla
                }
                lista_filas_final.append(fila_datos)
                tareas_agregadas += 1

        except Exception as e:
            print(f"❌ Error procesando historia: {historia['Title'][:30]}... - {e}")
            continue

    # Guardar resultados
    if lista_filas_final:
        shutil.copy(ARCHIVO_PLANTILLA, ARCHIVO_SALIDA)
        wb = openpyxl.load_workbook(ARCHIVO_SALIDA)
        ws = wb.active

        # Mapeo de columnas basado en la plantilla original
        columnas_mapa = {
            "EPIC": 1,  # A
            "ADO HU ID": 2,  # B
            "USER STORY": 3,  # C
            "ACCEPTANCE CRITERIA": 4,  # D
            "OPTION": 5,  # E
            "ID TASK": 6,  # F
            "TASK": 7,  # G
            "ROL": 8,  # H
            "TIME": 9,  # I
            # Las columnas J, K, L, M, N, O, P, Q tienen fórmulas y no se escriben
        }

        for row_idx, fila in enumerate(lista_filas_final, start=2):
            for key, value in fila.items():
                if key in columnas_mapa:
                    col_idx = columnas_mapa[key]
                    ws.cell(row=row_idx, column=col_idx, value=value)

        wb.save(ARCHIVO_SALIDA)

        # Estadísticas detalladas
        total_historias = len(
            set(fila["ADO HU ID"] for fila in lista_filas_final if fila["ADO HU ID"])
        )
        total_tareas = len(lista_filas_final)
        total_horas = sum(fila["TIME"] for fila in lista_filas_final)
        promedio_tareas = total_tareas / total_historias if total_historias > 0 else 0
        promedio_horas = total_horas / total_historias if total_historias > 0 else 0

        print(f"\n🎉 ESTIMACIÓN PRECISIÓN TÉCNICA COMPLETADA")
        print(f"   📊 {total_historias} historias procesadas")
        print(f"   🔧 {total_tareas} tareas técnicas robustas")
        print(f"   ⏱️  {total_horas} horas totales estimadas")
        print(
            f"   📈 Promedio: {promedio_tareas:.1f} tareas y {promedio_horas:.1f}h por historia"
        )
        print(f"   💾 Archivo: '{ARCHIVO_SALIDA}'")
    else:
        print("❌ No se generaron estimaciones.")


if __name__ == "__main__":
    procesar_estimaciones_precision()

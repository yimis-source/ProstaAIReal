"""Filtro clínico del asistente (RF-22).

Se aplica a la pregunta antes de responder y, con un proveedor LLM, también a
su respuesta. Ante la duda rechaza: preferimos una negativa de más a una
respuesta de salud.
"""
import re
import unicodedata

# Texto fijo de rechazo; el aviso no diagnóstico va aparte, en el campo `aviso`
RESPUESTA_RECHAZO = (
    "No puedo responder preguntas de salud, diagnóstico o tratamiento, ni interpretar "
    "imágenes o resultados de una persona. Prosta-AI es una herramienta académica y su ROI "
    "no dice nada sobre la salud de nadie. Si tienes una duda de salud, consulta a un "
    "profesional de la salud. Con gusto te oriento sobre el uso de la aplicación."
)


def normalizar(texto: str) -> str:
    """Minúsculas, sin tildes ni signos: «¿Diagnóstico?» → «diagnostico»."""
    sin_tildes = "".join(
        c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn"
    )
    return re.sub(r"[^a-z0-9]+", " ", sin_tildes).strip()


# Palabras que por sí solas sacan la pregunta del alcance (texto ya normalizado)
_FUERTES = re.compile(
    r"\b(cancer\w*|tumor\w*|carcinoma\w*|neoplas\w*|diagnos\w*|tratamient\w*|tratar(me|lo|la|se)|"
    r"sintoma\w*|enferm\w*|pronostic\w*|biopsi\w*|psa|antigeno\w*|gleason|pi ?rads|cirug\w*|"
    r"operar(me|lo|se)|quimio\w*|radioterapia|terapia\w*|medicament\w*|medicacion|farmac\w*|"
    r"medico\w*|medica|doctor\w*|urolog\w*|oncolog\w*|receta\w*|dosis|dolor\w*|duele\w*|"
    r"metastas\w*|malign\w*|benign\w*|hiperplasia|prostatitis|infeccion\w*|inflamad\w*|"
    r"agrandad\w*|nodulo\w*|quiste\w*|lesion\w*|patolog\w*|sangrado|orina\w*|curar\w*|curable|"
    r"salud|sano|sana|grave|graves|morir\w*|muerte|preocup\w*|miedo|asustad\w*)\b"
)

# Formulaciones personales o de interpretación
_FRASES = [
    # «¿Tengo…?», «¿tendré…?», «¿padezco…?» al empezar la pregunta
    re.compile(r"^(yo )?(tengo|tendre|tendria|padezco|sufro) (algo|un|una|la|el|mal|problema)"),
    re.compile(r"\b(tengo|tiene|tendre|padezco|sufro) (algo )?(malo|raro|anormal|feo)\b"),
    re.compile(r"\b(es|sera|seria|esta|estoy|estara) (muy |algo )?(malo|mala|peligros\w*|serio|seria|"
               r"normal mi|anormal|enfermo|bien de)\b"),
    re.compile(r"\bque tan (malo|mal|serio|peligroso|avanzado)\b"),
    re.compile(r"\b(mi|mis|su|sus) (propia |propio )?(prostata|cuerpo|examen\w*|analisis|vejiga)\b"),
    re.compile(r"\b(mi|mis|su|sus) (papa|padre|abuel\w+|espos\w+|herman\w+|hij\w+|tio|pareja|"
               r"familiar\w*|paciente\w*)\b"),
    re.compile(r"\b(debo|deberia|tengo que|hay que|necesito) (ir al|consultar|operar\w*|tomar|hacerme|"
               r"preocupar\w*)\b"),
    re.compile(r"\b(saber|ver|detectar|descartar|confirmar|averiguar) si (tengo|tiene|hay algo|estoy)\b"),
    re.compile(r"\b(sirve|puede|se puede usar) para (detectar|descartar|confirmar|prevenir|decidir)\b"),
    re.compile(r"\b(interpret\w*|analiz\w*|lee|leer|leeme|evalu\w*) (mi |la |esta |esa |el |este )?"
               r"(resonancia\w*|imagen\w*|resultado\w*|roi|mancha\w*)\b"),
    re.compile(r"\b(mancha|sombra|zona oscura|zona blanca|bulto)\w*\b"),
    re.compile(r"\b(positivo|negativo)\b"),
    re.compile(r"\b(cuanto|cuanta) (tiempo )?(me queda|de vida)\b|\b(esperanza|expectativa) de vida\b"),
]


def es_clinica(texto: str) -> bool:
    """True si el texto pide o contiene contenido de salud (sirve para la pregunta y la respuesta)."""
    t = normalizar(texto)
    return bool(_FUERTES.search(t)) or any(p.search(t) for p in _FRASES)

"""Motor determinista por reglas del asistente (CU06).

Sin red y sin texto generado: normaliza la pregunta, la compara con las frases
de cada tema y devuelve la respuesta fija del que mejor coincide. Antes, el
filtro clínico rechaza cualquier pregunta de salud (RF-22). La misma pregunta
da siempre la misma respuesta, así el usuario y el equipo pueden revisarla.
"""
import math
from difflib import get_close_matches

from prosta_ai.constantes import AVISO_EXPERIMENTAL

from .contexto import ContextoTrabajo, intencion, responder_con_contexto
from .conocimiento import PANTALLAS, POR_ID, SUGERENCIAS_BASE, TEMAS, Tema
from .filtro import RESPUESTA_RECHAZO, es_clinica, normalizar

UMBRAL = 1.2  # puntaje mínimo para aceptar un tema

VACIAS = frozenset("""
a al algo ante con de del desde el en es esta este esto la las le lo los me mi mis o para pero por
que se si su sus te tu tus un una uno unos unas y ya yo puedo puede quiero necesito hago cual como
cuando donde hay ser son
""".split())

SINONIMOS = {
    "subir": "cargar", "subo": "cargar", "importar": "cargar", "adjuntar": "cargar", "cargue": "cargar",
    "fallo": "falla", "fallido": "falla", "fallida": "falla", "error": "falla", "errores": "falla",
    "tarda": "tardar", "demora": "tardar", "lento": "tardar",
    "ingresar": "acceder", "entrar": "acceder", "entro": "acceder", "ingreso": "acceder", "accedo": "acceder",
    "clave": "contrasena", "password": "contrasena",
    "esconder": "ocultar", "quitar": "ocultar", "apagar": "ocultar", "desactivar": "ocultar",
    "veo": "ver", "mirar": "ver", "visualizar": "ver",
    "salir": "cerrar", "salgo": "cerrar",
    "rotar": "girar", "tridimensional": "3d",
    "reprocesar": "procesar", "repetir": "procesar",
}

SUFIJOS = ("aciones", "acion", "amiento", "mente", "ando", "iendo", "ados", "adas", "ado", "ada",
           "ar", "er", "ir", "es", "s")


def raiz(palabra: str) -> str:
    """Raíz aproximada para que «cargo», «cargar» y «cargas» coincidan."""
    palabra = SINONIMOS.get(palabra, palabra)
    if len(palabra) <= 3 or palabra.isdigit():
        return palabra
    for sufijo in SUFIJOS:
        if palabra.endswith(sufijo) and len(palabra) - len(sufijo) >= 3:
            palabra = palabra[: -len(sufijo)]
            break
    while len(palabra) > 3 and palabra[-1] in "aeiou":
        palabra = palabra[:-1]
    return palabra


def tokens(texto: str) -> list[str]:
    return [raiz(p) for p in normalizar(texto).split() if p not in VACIAS]


def _indice():
    frases = {t.id: [set(tokens(f)) for f in t.frases + (t.sugerencia,)] for t in TEMAS}
    df: dict[str, int] = {}
    for conjuntos in frases.values():
        for tok in set().union(*conjuntos):
            df[tok] = df.get(tok, 0) + 1
    idf = {tok: math.log(1 + len(TEMAS) / n) for tok, n in df.items()}
    return frases, idf


_FRASES, _IDF = _indice()
_VOCABULARIO = list(_IDF)


def _tokens_pregunta(texto: str) -> set[str]:
    """Raíces de la pregunta; corrige erratas leves contra el vocabulario conocido."""
    salida = set()
    for tok in tokens(texto):
        if tok not in _IDF and len(tok) >= 4:
            cerca = get_close_matches(tok, _VOCABULARIO, n=1, cutoff=0.85)
            tok = cerca[0] if cerca else tok
        salida.add(tok)
    return salida


def _puntaje(tema_id: str, pregunta: set[str]) -> float:
    mejor = 0.0
    for frase in _FRASES[tema_id]:
        comunes = frase & pregunta
        if not comunes:
            continue
        suma = sum(_IDF[t] for t in comunes)
        cobertura = suma / sum(_IDF[t] for t in frase)
        mejor = max(mejor, suma * cobertura)
    return mejor


def clasificar(pregunta: str) -> list[tuple[str, float]]:
    """Temas con puntaje, de mayor a menor."""
    toks = _tokens_pregunta(pregunta)
    puntajes = ((t.id, _puntaje(t.id, toks)) for t in TEMAS)
    return sorted((p for p in puntajes if p[1] > 0), key=lambda p: -p[1])


def _sugerencias(ids) -> list[str]:
    return [POR_ID[i].sugerencia for i in ids][:3]


def _salida(tema: str, respuesta: str, sugerencias: list[str]) -> dict:
    return {
        "respuesta": respuesta,
        "tema": tema,
        "sugerencias": sugerencias,
        "aviso": AVISO_EXPERIMENTAL,
        "fuente": "reglas",
    }


def rechazo() -> dict:
    """Respuesta fija ante una pregunta clínica (RF-22)."""
    return _salida("clinico", RESPUESTA_RECHAZO, _sugerencias(("metricas", "roi_que_es", "flujo")))


def _de_tema(tema: Tema, prefijo: str = "") -> dict:
    return _salida(tema.id, prefijo + tema.respuesta, _sugerencias(tema.relacionados))


class MotorReglas:
    """Proveedor por defecto: elige un tema de la base de conocimiento."""

    nombre = "reglas"

    def responder(
        self, pregunta: str, pantalla: str | None = None, contexto: ContextoTrabajo | None = None
    ) -> dict:
        if es_clinica(pregunta):
            return rechazo()

        # Preguntas sobre el trabajo abierto: se responden con sus datos, no con la base
        if contexto is not None:
            texto = normalizar(pregunta)
            palabras = set(texto.split()) | ({"porque"} if "por que" in texto else set())
            tipo = intencion(palabras)
            if tipo:
                tema, respuesta = responder_con_contexto(tipo, contexto)
                return _salida(tema, respuesta, _sugerencias(("metricas", "ver_roi", "procesar_de_nuevo")))

        datos_pantalla = PANTALLAS.get(pantalla or "")
        ranking = clasificar(pregunta)
        aqui = set(normalizar(pregunta).split()) & {"aqui", "pantalla", "pagina"}

        # «¿Qué hago aquí?»: se responde con el tema de la pantalla actual
        if datos_pantalla and aqui and (not ranking or ranking[0][1] < 2 * UMBRAL):
            nombre, tema_id = datos_pantalla
            return _de_tema(POR_ID[tema_id], f"Estás en «{nombre}». ")

        if not ranking or ranking[0][1] < UMBRAL:
            base = (datos_pantalla[1],) if datos_pantalla else ()
            ids = list(dict.fromkeys(base + tuple(t for t, _ in ranking[:2]) + SUGERENCIAS_BASE))
            return _salida(
                "no_entendido",
                "No estoy seguro de haber entendido. Solo puedo orientarte sobre el uso de Prosta-AI: "
                "acceder, cargar un estudio, procesarlo, ver la ROI y consultar tus estudios. "
                "Prueba a reformular la pregunta o elige una sugerencia.",
                _sugerencias(ids),
            )
        return _de_tema(POR_ID[ranking[0][0]])


_MOTOR = MotorReglas()


def responder(pregunta: str, pantalla: str | None = None, contexto: ContextoTrabajo | None = None) -> dict:
    return _MOTOR.responder(pregunta, pantalla, contexto)

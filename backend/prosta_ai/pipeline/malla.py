"""Malla de superficie de la ROI para el visor 3D (CU04).

Sin dependencias nuevas: cada cara de vóxel que separa la máscara del fondo se vuelve
un cuadrado y cada cuadrado, dos triángulos. Los vértices van en las esquinas de los
vóxeles y se llevan a milímetros con la matriz afín del NIfTI en orientación RAS.
Si la malla pasa de `MAX_TRIANGULOS`, la máscara se submuestrea por bloques.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import nibabel as nib
import numpy as np

MAX_TRIANGULOS = 60_000
DECIMALES = 2


@dataclass
class Malla:
    vertices: np.ndarray  # float (n, 3), mm
    caras: np.ndarray  # int (m, 3), índices en `vertices`
    espaciado: tuple[float, float, float]  # mm por vóxel de la rejilla usada
    # Volumen original (sin submuestrear) en el que se calculó la malla: forma (x, y, z) y afín
    # RAS 4×4 de índices de vóxel a mm. Con ellos el visor 3D ubica los cortes junto a la malla.
    forma: tuple[int, int, int] | None = None
    afin: np.ndarray | None = None

    def como_json(self) -> dict:
        cuerpo = {
            "vertices": np.round(self.vertices, DECIMALES).tolist(),
            "caras": self.caras.tolist(),
            "espaciado": [round(float(e), 4) for e in self.espaciado],
            "unidades": "mm",
        }
        if self.forma is not None and self.afin is not None:
            cuerpo["volumen"] = {
                "forma": [int(n) for n in self.forma],
                "afin": np.round(np.asarray(self.afin, dtype=np.float64), 6).tolist(),
            }
        return cuerpo


def _submuestrear(mascara: np.ndarray, factor: int) -> np.ndarray:
    """Un bloque de `factor`³ vóxeles queda marcado si alguno lo está."""
    if factor == 1:
        return mascara
    forma = [-(-n // factor) * factor for n in mascara.shape]
    relleno = np.zeros(forma, dtype=bool)
    relleno[tuple(slice(0, n) for n in mascara.shape)] = mascara
    x, y, z = (n // factor for n in forma)
    return relleno.reshape(x, factor, y, factor, z, factor).any(axis=(1, 3, 5))


def _caras_de_borde(mascara: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Esquinas (enteras) y triángulos de las caras entre la máscara y el fondo.

    Las normales quedan hacia fuera (orden antihorario visto desde fuera).
    """
    m = np.pad(mascara, 1)
    quads = []
    for eje in range(3):
        b, c = (eje + 1) % 3, (eje + 2) % 3
        e_b = np.eye(3, dtype=np.int64)[b]
        e_c = np.eye(3, dtype=np.int64)[c]
        delante = np.roll(m, -1, axis=eje)  # en v, el valor de v + 1
        detras = np.roll(m, 1, axis=eje)  # en v, el valor de v - 1
        for sentido, borde in ((1, m & ~delante), (-1, m & ~detras)):
            v = np.argwhere(borde) - 1  # índice en la máscara sin relleno
            if len(v) == 0:
                continue
            # La esquina k separa los vóxeles k - 1 y k
            base = v.copy()
            if sentido == 1:
                base[:, eje] += 1
            p0, p1, p2, p3 = base, base + e_b, base + e_b + e_c, base + e_c
            quad = np.stack([p0, p1, p2, p3] if sentido == 1 else [p0, p3, p2, p1], axis=1)
            quads.append(quad)
    if not quads:
        return np.zeros((0, 3), dtype=np.int64), np.zeros((0, 3), dtype=np.int64)
    quads = np.concatenate(quads)  # (n, 4, 3)
    esquinas, inverso = np.unique(quads.reshape(-1, 3), axis=0, return_inverse=True)
    idx = inverso.reshape(-1, 4)
    caras = np.concatenate([idx[:, [0, 1, 2]], idx[:, [0, 2, 3]]])
    return esquinas, caras


def malla_de_mascara(mascara: np.ndarray, afin: np.ndarray, max_triangulos: int = MAX_TRIANGULOS) -> Malla:
    """Malla en mm de una máscara booleana (x, y, z) con su afín RAS."""
    mascara = np.asarray(mascara, dtype=bool)
    zooms = np.sqrt((afin[:3, :3] ** 2).sum(axis=0))
    factor = 1
    while True:
        esquinas, caras = _caras_de_borde(_submuestrear(mascara, factor))
        if len(caras) <= max_triangulos or max(mascara.shape) <= factor:
            break
        factor += 1
    # Esquina entera k de la rejilla = índice k * factor - 0.5 de la original
    # y la afín completa (escala por el espaciado y traslación) la lleva a mm
    indices = esquinas * factor - 0.5
    vertices = indices @ afin[:3, :3].T + afin[:3, 3]
    return Malla(
        vertices.astype(np.float64), caras.astype(np.int64), tuple(float(z) * factor for z in zooms),
        forma=tuple(int(n) for n in mascara.shape), afin=np.asarray(afin, dtype=np.float64),
    )


def malla_de_nifti(ruta_mascara: Path) -> Malla:
    """Malla de un NIfTI en orientación canónica RAS, la misma de los cortes PNG (visualizacion.py)."""
    img = nib.as_closest_canonical(nib.load(str(ruta_mascara)))
    datos = np.asarray(img.dataobj)
    if datos.ndim == 4:
        datos = datos[..., 0]
    return malla_de_mascara(datos > 0.5, img.affine)

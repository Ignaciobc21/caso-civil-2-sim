"""Comprobaciones de las capas 2 y 3. Ejecutar con: python -m pytest tests"""
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from capa1_balance_enlace import C, R_GEO_KM, R_TIERRA_KM  # noqa: E402
from capa2_crecida import elegir_forma_de_onda  # noqa: E402
from capa3_retardo import retardos  # noqa: E402

FORMAS = [["QPSK", 2, "1/3", 0.22], ["QPSK", 2, "1/2", 2.34],
          ["8PSK", 3, "2/3", 8.08], ["16QAM", 4, "5/6", 12.56]]


@pytest.mark.parametrize("es_n0, esperada", [
    (0.0, None), (0.22, "1/3"), (3.0, "1/2"), (9.0, "2/3"), (20.0, "5/6")])
def test_acm_elige_la_mejor_que_cabe(es_n0, esperada):
    f = elegir_forma_de_onda(es_n0, FORMAS)
    assert (f and f[2]) == esperada


def test_retardos_suman_los_tramos():
    p = {"ubicacion": {"latitud_deg": 0.0, "longitud_deg": -30.0},
         "satelite": {"longitud_orbital_deg": -30.0},
         "escenario": {"periodo_lectura_normal_s": 60},
         "deteccion_fallo": {"periodo_sonda_s": 10, "sondas_perdidas": 3},
         "respaldo_4g": {"tiempo_conmutacion_s": 0.1, "retardo_s": 0.05}}
    salto = 2 * (R_GEO_KM - R_TIERRA_KM) * 1e3 / C  # punto subsatélite
    sat, cuatro_g = (sum(t for _, t in tr) for tr in retardos(p).values())
    assert sat == pytest.approx(60 + 3 * salto)
    assert cuatro_g == pytest.approx(60 + 30 + 0.1 + 0.05)

"""Comprobaciones de la capa 4. Ejecutar con: python -m pytest tests"""
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from capa1_balance_enlace import C, R_GEO_KM, R_TIERRA_KM  # noqa: E402
from capa4_aviso import presupuesto  # noqa: E402

P = {"ubicacion": {"latitud_deg": 0.0, "longitud_deg": -30.0},
     "satelite": {"longitud_orbital_deg": -30.0},
     "escenario": {"periodo_lectura_normal_s": 60, "distancia_presa_pueblo_km": 5},
     "deteccion_fallo": {"periodo_sonda_s": 10, "sondas_perdidas": 3},
     "respaldo_4g": {"tiempo_conmutacion_s": 0.1, "retardo_s": 0.05}}


def test_presupuesto_resta_el_enlace_al_tiempo_de_llegada():
    s = presupuesto(P, [10, 20])
    assert s["llegada_min"] == pytest.approx([30, 15])  # 5 km a 10 y a 20 km/h
    salto = 2 * (R_GEO_KM - R_TIERRA_KM) * 1e3 / C
    sat, cuatro_g = s["casos"].values()
    assert sat["enlace_min"] == pytest.approx((60 + 3 * salto) / 60)
    assert sat["queda_min"] == pytest.approx([30 - sat["enlace_min"], 15 - sat["enlace_min"]])
    assert cuatro_g["enlace_min"] == pytest.approx((60 + 30 + 0.1 + 0.05) / 60)


def test_velocidad_limite_agota_el_tiempo():
    caso = next(iter(presupuesto(P, [10])["casos"].values()))
    s = presupuesto(P, [caso["v_limite_km_h"]])
    assert next(iter(s["casos"].values()))["queda_min"][0] == pytest.approx(0, abs=1e-9)

"""Comprobaciones de la capa 1. Ejecutar con: python -m pytest tests"""
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from capa1_balance_enlace import (  # noqa: E402
    R_GEO_KM, R_TIERRA_KM, cargar_parametros, fspl_db, ganancia_antena_dbi, geometria)


def test_punto_subsatelite():
    el, d = geometria(0.0, 10.0, 10.0)
    assert el == pytest.approx(90.0)
    assert d == pytest.approx(R_GEO_KM - R_TIERRA_KM)


def test_elevacion_coincide_con_itur():
    from itur.utils import elevation_angle
    for lat, lon, lon_sat in [(41.5, -4.7, 0.0), (41.5, -4.7, -30.0), (60.0, 20.0, 19.2)]:
        esperado = elevation_angle(R_GEO_KM - R_TIERRA_KM, 0.0, lon_sat, lat, lon)
        assert geometria(lat, lon, lon_sat)[0] == pytest.approx(float(esperado), abs=1e-6)


def test_fspl():
    assert fspl_db(1.0, 1.0) == pytest.approx(20 * np.log10(4 * np.pi * 1e3 * 1e9 / 299_792_458.0), abs=0.01)
    assert fspl_db(2.0, 1.0) - fspl_db(1.0, 1.0) == pytest.approx(6.02, abs=0.01)


def test_ganancia_antena():
    # 10·log10(0.6·(π·1.2·14e9/c)²) calculado a mano
    assert ganancia_antena_dbi(1.2, 14.0, 0.6) == pytest.approx(42.69, abs=0.01)


def test_para_si_faltan_parametros(tmp_path):
    f = tmp_path / "p.yaml"
    f.write_text("ubicacion:\n  latitud_deg:\n    valor: null\n    fuente: PENDIENTE\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="ubicacion.latitud_deg"):
        cargar_parametros(f)

"""Capa 1: balance del enlace de retorno presa -> satélite GEO.

Calcula elevación, distancia, pérdidas, C/N0 y margen frente a la atenuación atmosférica
(ITU-R P.618 vía itur) para cada porcentaje de tiempo excedido. Todos los datos salen de
parametros.yaml; si falta alguno, el script lo dice y para.

Uso (desde la raíz del repo):  python src/capa1_balance_enlace.py
"""
from pathlib import Path
import sys

import numpy as np
import yaml

RAIZ = Path(__file__).resolve().parents[1]
R_TIERRA_KM = 6371.0  # mismo radio que usa itur.utils.elevation_angle
R_GEO_KM = 42164.17
K_BOLTZMANN_DB = -228.6  # dBW/K/Hz
C = 299_792_458.0

# (sección, parámetro) que necesita esta capa
NECESARIOS = [
    ("ubicacion", "latitud_deg"),
    ("ubicacion", "longitud_deg"),
    ("satelite", "longitud_orbital_deg"),
    ("satelite", "frecuencia_subida_ghz"),
    ("satelite", "g_t_db_k"),
    ("terminal_presa", "diametro_antena_m"),
    ("terminal_presa", "potencia_tx_w"),
    ("terminal_presa", "eficiencia_antena"),
    ("retorno", "tasa_simbolos_baud"),
    ("retorno", "es_n0_requerido_db"),
]


def cargar_parametros(ruta=RAIZ / "parametros.yaml", necesarios=NECESARIOS):
    """Devuelve {sección: {parámetro: valor}} y para si falta algún valor necesario."""
    crudo = yaml.safe_load(Path(ruta).read_text(encoding="utf-8"))
    p = {sec: {k: v["valor"] for k, v in campos.items()} for sec, campos in crudo.items()}
    faltan = [f"{s}.{k}" for s, k in necesarios if p.get(s, {}).get(k) is None]
    if faltan:
        sys.exit("Faltan valores en parametros.yaml (PENDIENTE):\n  " + "\n  ".join(faltan))
    return p


def geometria(lat_deg, lon_deg, lon_sat_deg):
    """Elevación (grados) y distancia oblicua (km) a un GEO. Tierra esférica."""
    lat, dlon = np.radians(lat_deg), np.radians(lon_deg - lon_sat_deg)
    cos_g = np.cos(lat) * np.cos(dlon)  # ángulo central estación-punto subsatélite
    d = np.sqrt(R_TIERRA_KM**2 + R_GEO_KM**2 - 2 * R_TIERRA_KM * R_GEO_KM * cos_g)
    el = np.degrees(np.arccos(np.clip(R_GEO_KM * np.sqrt(1 - cos_g**2) / d, -1, 1)))
    return el, d


def fspl_db(d_km, f_ghz):
    return 92.45 + 20 * np.log10(d_km) + 20 * np.log10(f_ghz)


def ganancia_antena_dbi(d_m, f_ghz, eficiencia):
    return 10 * np.log10(eficiencia * (np.pi * d_m * f_ghz * 1e9 / C) ** 2)


def balance(p, porcentajes):
    """Balance del enlace de subida para cada porcentaje de tiempo excedido."""
    import itur  # import tardío: tarda en cargar y los tests de geometría no lo necesitan

    u, s, t, r = p["ubicacion"], p["satelite"], p["terminal_presa"], p["retorno"]
    f = s["frecuencia_subida_ghz"]
    el, d = geometria(u["latitud_deg"], u["longitud_deg"], s["longitud_orbital_deg"])
    g_tx = ganancia_antena_dbi(t["diametro_antena_m"], f, t["eficiencia_antena"])
    pire = 10 * np.log10(t["potencia_tx_w"]) + g_tx
    perdidas = fspl_db(d, f)
    # Lluvia + gases + nubes + centelleo. R001 = None -> itur lo saca de P.837.
    atenuacion = itur.atmospheric_attenuation_slant_path(
        u["latitud_deg"], u["longitud_deg"], f, el, np.asarray(porcentajes),
        t["diametro_antena_m"], eta=t["eficiencia_antena"],
        R001=p.get("lluvia", {}).get("tasa_r001_mm_h"),
    ).value
    # shortcut: solo el salto de subida (la lluvia está en la presa); el de bajada al hub se
    # supone no limitante. Añadirlo si el G/T del hub o la PIRE del satélite resultan justos.
    cn0_cielo_claro = pire - perdidas + s["g_t_db_k"] - K_BOLTZMANN_DB
    cn0_requerido = r["es_n0_requerido_db"] + 10 * np.log10(r["tasa_simbolos_baud"])
    return {
        "elevacion_deg": el, "distancia_km": d, "ganancia_tx_dbi": g_tx, "pire_dbw": pire,
        "fspl_db": perdidas, "cn0_cielo_claro_dbhz": cn0_cielo_claro,
        "cn0_requerido_dbhz": cn0_requerido,
        "margen_cielo_claro_db": cn0_cielo_claro - cn0_requerido,
        "porcentajes": np.asarray(porcentajes), "atenuacion_db": atenuacion,
        "margen_db": cn0_cielo_claro - atenuacion - cn0_requerido,
    }


def main():
    import matplotlib.pyplot as plt

    b = balance(cargar_parametros(), np.geomspace(1e-3, 5, 60))  # rango válido de P.618
    for k in ("elevacion_deg", "distancia_km", "ganancia_tx_dbi", "pire_dbw", "fspl_db",
              "cn0_cielo_claro_dbhz", "cn0_requerido_dbhz", "margen_cielo_claro_db"):
        print(f"{k:24s} {b[k]:10.2f}")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.semilogx(b["porcentajes"], b["atenuacion_db"], label="Atenuación atmosférica (P.618)")
    ax.axhline(b["margen_cielo_claro_db"], color="k", ls="--", label="Margen en cielo claro")
    ax.set(xlabel="Porcentaje de tiempo excedido (%)", ylabel="dB",
           title="Capa 1: atenuación frente al margen del enlace de subida")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    salida = RAIZ / "figuras" / "capa1_margen_lluvia.png"
    salida.parent.mkdir(exist_ok=True)
    fig.savefig(salida, dpi=200, bbox_inches="tight")
    print(f"Figura guardada en {salida}")


if __name__ == "__main__":
    main()

"""Capa 2: la crecida en el tiempo.

Una tormenta sintética recorre los escenarios 0 -> 3 de la presa. Cada tramo tiene la lluvia
que se supera un % del tiempo en la ubicación (ITU-R P.837) y la atenuación que se supera ese
mismo % (P.618, igual que en la capa 1). Con la Es/N0 que queda, el ACM elige la forma de onda
DVB-RCS2 más eficiente que cierra el enlace; de ahí sale el caudal disponible.

Uso (desde la raíz del repo):  python src/capa2_crecida.py
"""
from fractions import Fraction

import numpy as np

from capa1_balance_enlace import NECESARIOS, RAIZ, balance, cargar_parametros

NECESARIOS_CAPA2 = NECESARIOS + [
    ("retorno", "formas_de_onda"),
    ("lluvia", "serie_sintetica"),
    ("requisitos", "caudal_minimo_bps"),
]


def elegir_forma_de_onda(es_n0_db, formas):
    """ACM: la forma de onda de mayor caudal cuya Es/N0 requerida cabe. None si ninguna cabe."""
    validas = [f for f in formas if f[3] <= es_n0_db]
    return max(validas, key=lambda f: f[1] * Fraction(f[2]), default=None)


def simular(p):
    tramos = p["lluvia"]["serie_sintetica"]
    porcentajes = np.array([t[2] for t in tramos], dtype=float)
    b = balance(p, porcentajes)
    rs = p["retorno"]["tasa_simbolos_baud"]
    # shortcut: tramos de lluvia constante y sin margen de histéresis del ACM; si se quiere ver
    # el ACM saltando, cambiar a una serie con más tramos o rampas.
    es_n0 = b["cn0_cielo_claro_dbhz"] - b["atenuacion_db"] - 10 * np.log10(rs)
    formas = [elegir_forma_de_onda(e, p["retorno"]["formas_de_onda"]) for e in es_n0]
    caudal = [0.0 if f is None else rs * f[1] * float(Fraction(f[2])) for f in formas]
    return {
        "bordes_h": np.concatenate([[0], np.cumsum([t[1] for t in tramos])]),
        "escenarios": [t[0] for t in tramos],
        "lluvia_mm_h": lluvia_mm_h(p, porcentajes),
        "atenuacion_db": b["atenuacion_db"], "es_n0_db": es_n0,
        "formas": formas, "caudal_bps": np.array(caudal),
    }


def lluvia_mm_h(p, porcentajes):
    from itur.models.itu837 import rainfall_rate
    u = p["ubicacion"]
    return np.array([rainfall_rate(u["latitud_deg"], u["longitud_deg"], q).value for q in porcentajes])


def main():
    import matplotlib.pyplot as plt

    p = cargar_parametros(necesarios=NECESARIOS_CAPA2)
    s = simular(p)
    bordes = s["bordes_h"]
    minimo = p["requisitos"]["caudal_minimo_bps"]

    print(f"{'esc.':>4} {'horas':>11} {'lluvia mm/h':>11} {'A dB':>6} {'Es/N0 dB':>8} "
          f"{'forma de onda':>14} {'caudal kbps':>11}")
    for i, f in enumerate(s["formas"]):
        nombre = "SIN SERVICIO" if f is None else f"{f[0]} {f[2]}"
        print(f"{s['escenarios'][i]:>4} {bordes[i]:5.0f}-{bordes[i+1]:<5.0f} "
              f"{s['lluvia_mm_h'][i]:11.1f} {s['atenuacion_db'][i]:6.2f} {s['es_n0_db'][i]:8.2f} "
              f"{nombre:>14} {s['caudal_bps'][i] / 1e3:11.1f}")

    fig, ax = plt.subplots(3, 1, figsize=(8, 7), sharex=True)
    ax[0].stairs(s["lluvia_mm_h"], bordes, fill=True, alpha=0.6)
    ax[0].set_ylabel("Lluvia (mm/h)")
    for i, e in enumerate(s["escenarios"]):
        ax[0].text((bordes[i] + bordes[i + 1]) / 2, ax[0].get_ylim()[1] * 0.85,
                   f"Esc. {e}", ha="center")
    ax[1].stairs(s["atenuacion_db"], bordes, color="tab:red", baseline=None,
                  label="Atenuación (P.618)")
    ax[1].stairs(s["es_n0_db"], bordes, color="tab:blue", baseline=None,
                  label="Es/N0 disponible")
    ax[1].axhline(min(f[3] for f in p["retorno"]["formas_de_onda"]), color="k", ls=":",
                  label="Es/N0 mínima (QPSK 1/3)")
    ax[1].set_ylabel("dB")
    ax[1].legend(fontsize=8)
    ax[2].stairs(s["caudal_bps"] / 1e3, bordes, color="tab:green", baseline=None,
                  label="Caudal con ACM")
    ax[2].axhline(minimo / 1e3, color="k", ls="--", label="Caudal mínimo de la presa")
    for i, f in enumerate(s["formas"]):
        if f is None:
            ax[2].axvspan(bordes[i], bordes[i + 1], color="red", alpha=0.2)
        ax[2].text((bordes[i] + bordes[i + 1]) / 2, s["caudal_bps"][i] / 1e3,
                   "corte" if f is None else f"{f[0]} {f[2]}", ha="center", va="bottom",
                   fontsize=8)
    ax[2].set(ylabel="Caudal (kbit/s)", xlabel="Tiempo (h)", ylim=(0, None))
    ax[2].legend(fontsize=8, loc="lower left")
    for a in ax:
        a.grid(True, alpha=0.3)
    fig.suptitle("Capa 2: la tormenta que sube el embalse degrada el enlace")
    salida = RAIZ / "figuras" / "capa2_crecida.png"
    salida.parent.mkdir(exist_ok=True)
    fig.savefig(salida, dpi=200, bbox_inches="tight")
    print(f"Figura guardada en {salida}")


if __name__ == "__main__":
    main()

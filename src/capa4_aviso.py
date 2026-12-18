"""Capa 4: ¿cuánto tiempo queda para avisar al pueblo?

Compara el retardo de la alerta hasta el centro de control (capa 3) con el tiempo que tarda
la onda de crecida en recorrer la distancia presa -> pueblo. La velocidad de la onda no es un
dato: se barre (parametros.yaml). Lo que queda tras el enlace es el presupuesto de tiempo para
la decisión del centro de control, el 112 y los puntos de aviso.

Uso (desde la raíz del repo):  python src/capa4_aviso.py
"""
import numpy as np

from capa3_retardo import NECESARIOS_CAPA3, RAIZ, cargar_parametros, retardos

NECESARIOS_CAPA4 = NECESARIOS_CAPA3 + [
    ("escenario", "distancia_presa_pueblo_km"),
    ("escenario", "velocidad_onda_km_h"),
    ("requisitos", "aviso_poblacion_min"),
]


def presupuesto(p, velocidades_km_h):
    """Por caso del enlace y velocidad de onda: llegada, tiempo que queda y fracción gastada."""
    d_km = p["escenario"]["distancia_presa_pueblo_km"]
    v = np.asarray(velocidades_km_h, dtype=float)
    llegada_min = d_km / v * 60
    salida = {"llegada_min": llegada_min, "casos": {}}
    for caso, tramos in retardos(p).items():
        enlace_min = sum(t for _, t in tramos) / 60
        salida["casos"][caso] = {
            "enlace_min": enlace_min,
            "queda_min": llegada_min - enlace_min,
            "fraccion": enlace_min / llegada_min,
            # velocidad a la que el enlace se comería todo el tiempo de llegada
            "v_limite_km_h": d_km / (enlace_min / 60),
        }
    return salida


def main():
    import matplotlib.pyplot as plt

    p = cargar_parametros(necesarios=NECESARIOS_CAPA4)
    tabla = p["escenario"]["velocidad_onda_km_h"]
    aviso = p["requisitos"]["aviso_poblacion_min"]
    d_km = p["escenario"]["distancia_presa_pueblo_km"]
    s = presupuesto(p, tabla)

    print(f"Pueblo a {d_km} km de la presa. Plazo de aviso (esc. 3) y zona con aviso obligatorio: {aviso} min.")
    nombres = {c: c.replace("\n", " ") for c in s["casos"]}
    for (nombre, c) in s["casos"].items():
        print(f"\n{nombres[nombre]}: el enlace tarda {c['enlace_min']:.2f} min "
              f"({100 * c['enlace_min'] / aviso:.1f} % de {aviso} min).")
        print(f"  {'onda km/h':>9} {'llega en min':>12} {'queda min':>10} {'% gastado':>10}")
        for i, v in enumerate(tabla):
            print(f"  {v:9.1f} {s['llegada_min'][i]:12.1f} {c['queda_min'][i]:10.1f} "
                  f"{100 * c['fraccion'][i]:10.1f}")
        print(f"  El enlace solo agotaría el tiempo con una onda de {c['v_limite_km_h']:.0f} km/h.")

    v = np.geomspace(min(tabla), max(tabla), 100)
    curva = presupuesto(p, v)
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    ax.semilogx(v, curva["llegada_min"], color="k", label="Tiempo de llegada de la onda")
    for (nombre, c), color in zip(curva["casos"].items(), ("tab:blue", "tab:red")):
        ax.semilogx(v, c["queda_min"], color=color, ls="--" if color == "tab:red" else "-",
                    label=f"Queda tras el enlace: {nombres[nombre]}")
        ax2.semilogx(v, 100 * c["fraccion"], color=color, label=nombres[nombre])
    ax.axhline(aviso, color="gray", ls="--", label=f"Referencia de {aviso} min (plazo y zona)")
    for a in (ax, ax2):
        a.axvline(d_km / (aviso / 60), color="gray", ls=":")
    ax.set(ylabel="Minutos", title=f"Capa 4: tiempo para avisar al pueblo ({d_km} km aguas abajo)")
    ax2.set(xlabel="Velocidad media de la onda (km/h); línea de puntos: llega a los "
            f"{aviso} min", ylabel="% del tiempo de llegada\nque gasta el enlace", ylim=(0, None))
    ax2.set_xticks(tabla, [str(x) for x in tabla])
    ax2.xaxis.set_minor_formatter(plt.NullFormatter())
    for a in (ax, ax2):
        a.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=7, loc="upper right")
    ax2.legend(fontsize=7, loc="upper left")
    salida = RAIZ / "figuras" / "capa4_aviso.png"
    salida.parent.mkdir(exist_ok=True)
    fig.savefig(salida, dpi=200, bbox_inches="tight")
    print(f"\nFigura guardada en {salida}")


if __name__ == "__main__":
    main()

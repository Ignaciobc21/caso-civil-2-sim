"""Capa 3: ¿llega la alerta a tiempo?

Suma, en el peor caso, los tramos que recorre una alerta desde que el nivel cruza el umbral
hasta que llega al centro de control, por satélite y por el respaldo 4G cuando el satélite se
cae. Lo compara con el requisito de alerta al 112.

Uso (desde la raíz del repo):  python src/capa3_retardo.py
"""
from capa1_balance_enlace import C, RAIZ, cargar_parametros, geometria

NECESARIOS_CAPA3 = [
    ("ubicacion", "latitud_deg"),
    ("ubicacion", "longitud_deg"),
    ("satelite", "longitud_orbital_deg"),
    ("escenario", "periodo_lectura_normal_s"),
    ("requisitos", "alerta_al_112_s"),
    ("respaldo_4g", "retardo_s"),
    ("respaldo_4g", "tiempo_conmutacion_s"),
    ("deteccion_fallo", "periodo_sonda_s"),
    ("deteccion_fallo", "sondas_perdidas"),
]


def retardos(p):
    """{caso: [(tramo, segundos), ...]} en el peor caso."""
    u, s = p["ubicacion"], p["satelite"]
    _, d_km = geometria(u["latitud_deg"], u["longitud_deg"], s["longitud_orbital_deg"])
    # shortcut: el hub se supone a la misma distancia del satélite que la presa y el tramo
    # hub -> centro de control se desprecia (red terrestre, decenas de ms).
    salto = 2 * d_km * 1e3 / C  # terminal -> satélite -> hub
    espera = p["escenario"]["periodo_lectura_normal_s"]  # peor caso: el umbral se cruza justo tras una lectura
    d, g = p["deteccion_fallo"], p["respaldo_4g"]
    return {
        "Satélite (cielo claro o\nlluvia con ACM)": [
            ("Espera a la siguiente lectura", espera),
            # DVB-RCS2 con asignación por demanda: pedir capacidad al hub y recibir el
            # plan de ráfagas (TBTP) antes de enviar los datos.
            ("Petición de capacidad (subida)", salto),
            ("Asignación TBTP (bajada)", salto),
            ("Datos por el GEO", salto),
        ],
        "Satélite caído,\nrespaldo 4G": [
            ("Espera a la siguiente lectura", espera),
            ("Detección del fallo", d["periodo_sonda_s"] * d["sondas_perdidas"]),
            ("Conmutación a 4G", g["tiempo_conmutacion_s"]),
            ("Datos por 4G", g["retardo_s"]),
        ],
    }


def main():
    import matplotlib.pyplot as plt

    p = cargar_parametros(necesarios=NECESARIOS_CAPA3)
    casos = retardos(p)
    limite = p["requisitos"]["alerta_al_112_s"]

    for caso, tramos in casos.items():
        total = sum(t for _, t in tramos)
        print(f"\n{caso.replace(chr(10), ' ')}: {total:.2f} s "
              f"({'CUMPLE' if total <= limite else 'NO CUMPLE'} los {limite} s)")
        for nombre, t in tramos:
            print(f"  {nombre:32s} {t:8.3f} s")

    colores = {}
    fig, ax = plt.subplots(figsize=(8, 3.5))
    for y, (caso, tramos) in enumerate(casos.items()):
        x = 0.0
        for nombre, t in tramos:
            color = colores.setdefault(nombre, f"C{len(colores)}")
            ax.barh(y, t, left=x, color=color, label=nombre if nombre not in ax.get_legend_handles_labels()[1] else None)
            x += t
        ax.text(x + 1, y, f"{x:.1f} s", va="center")
    ax.set_xlim(0, max(sum(t for _, t in tr) for tr in casos.values()) * 1.15)
    ax.axvline(limite, color="k", ls="--", label=f"Requisito alerta al 112 ({limite} s)")
    ax.set_yticks(range(len(casos)), list(casos))
    ax.set(xlabel="Retardo en el peor caso (s)",
           title="Capa 3: retardo de la alerta desde que se cruza el umbral")
    ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=2)
    ax.grid(True, axis="x", alpha=0.3)
    salida = RAIZ / "figuras" / "capa3_retardo.png"
    salida.parent.mkdir(exist_ok=True)
    fig.savefig(salida, dpi=200, bbox_inches="tight")
    print(f"\nFigura guardada en {salida}")


if __name__ == "__main__":
    main()

# Simulación del enlace VSAT presa → centro de control

Código de simulación del proyecto **PR2 – Critical Communications** de la asignatura *Tecnologías de
Comunicaciones para la Sociedad Conectada* (UC3M, curso 2026/27). La idea es ayudarnos de código y librerías de python, para sacar conclusiones de la viabilidad de nuestra propuesta

## Qué se simula

Escenario: una presa con un pueblo de unos 500 habitantes a 5 km valle abajo. Una crecida va
escalando por los escenarios 0 → 3 de los planes de emergencia de presas. El enlace principal de
datos de la presa es un **VSAT con DVB-RCS2 sobre un satélite GEO**; el secundario es 4G dedicado.

La idea central: la misma lluvia que sube el embalse atenúa el enlace por satélite.

| Capa | Qué calcula | Figura de la memoria |
|---|---|---|
| 1. Balance de enlace | Elevación, distancia, pérdidas, C/N₀ y margen frente a la lluvia | `figuras/capa1_margen_lluvia.png` (`src/capa1_balance_enlace.py`) |
| 2. Crecida en el tiempo | Lluvia sintética → atenuación → ModCod (ACM) → caudal disponible | `figuras/capa2_crecida.png` (`src/capa2_crecida.py`) |
| 3. Retardo extremo a extremo | Espera de lectura → acceso DVB-RCS2 → GEO → hub, y conmutación a 4G si cae el satélite | `figuras/capa3_retardo.png` (`src/capa3_retardo.py`) |
| 4. Tiempo para avisar al pueblo | Retardo de la capa 3 frente al tiempo de llegada de la onda de crecida al pueblo, barriendo la velocidad de la onda | `figuras/capa4_aviso.png` (`src/capa4_aviso.py`) |

## Cómo ejecutarlo

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```powershell
python src/capa1_balance_enlace.py
python src/capa2_crecida.py
python src/capa3_retardo.py
python src/capa4_aviso.py
python -m pytest tests
```

Si falta algún valor en `parametros.yaml`, el script lista cuáles y para.

## Hipótesis y límites

- Todos los parámetros están en [`parametros.yaml`](parametros.yaml), cada uno con su fuente.
  Los marcados `PENDIENTE` aún no tienen valor verificado y no deben darse por buenos.
- Capa 1: solo se calcula el salto de **subida** presa → satélite (donde llueve). El de bajada
  satélite → hub se supone no limitante. Tierra esférica; sin pérdidas de apuntamiento ni de
  alimentador. La atenuación incluye lluvia, gases, nubes y centelleo (ITU-R P.618, vía `itur`).
- Capa 2: la serie de lluvia es **sintética** (hipótesis del escenario), no un registro real. Va
  por tramos constantes; a cada escenario se le asigna un % del tiempo excedido y de ahí salen la
  lluvia (P.837) y la atenuación (P.618), como si lluvia y atenuación se superasen con la misma
  probabilidad. El ACM usa las formas de onda del **retorno DVB-RCS2** (no los ModCod de DVB-S2),
  con su Es/N₀ en AWGN para PER = 10⁻⁵ (ETSI TR 101 545-4, tabla 10.5). El caudal no descuenta
  preámbulos, pilotos ni tiempos de guarda, y no hay histéresis en el cambio de forma de onda.
- Capa 3: suma de tramos en el **peor caso**, sin colas ni simulación de eventos. El hub se supone
  a la misma distancia del satélite que la presa; el tramo hub → centro de control y el aviso del
  centro al 112 no se cuentan. El acceso DVB-RCS2 se modela como petición de capacidad + asignación
  (TBTP) + envío, un salto por el GEO cada uno, sin el tiempo de planificación del hub.

- Capa 4: la velocidad de la onda de crecida **no es un dato**, es un barrido de hipótesis (3-40 km/h,
  distancia fija de 5 km). El tiempo real sale del estudio de rotura de la presa. La capa no
  modela la decisión del centro de control, el 112 ni los puntos de aviso: calcula cuánto tiempo
  queda para ellos una vez la alerta llega al centro. Los 30 min aparecen en dos normas con sentido
  distinto: es el **plazo** para activar los avisos a la población en el escenario 3 (Directriz de
  protección civil de 2026, BOE-A-2026-9160) y define la **zona** que debe tener sistema de aviso,
  aquella a la que la onda llega en 30 min (RD 264/2021, Anexo I, 19.7). A 5 km, el pueblo cae en
  esa zona si la onda va a 10 km/h o más.

## Uso de IA generativa

Parte del código y se ha desarrollado con ayuda de IA generativa (Claude).

# Simulaciones con SPATpro

Comprobación cruzada de la capa 1 (`src/capa1_balance_enlace.py`) con SPATpro, una herramienta
de MATLAB compilada que tiene el grupo. Cada carpeta `simN_*` es una ejecución; `sin_renombrar/`
es donde se dejan los archivos nuevos antes de ordenarlos.

Los `.fig` se abren en MATLAB (`openfig('archivo.fig')`).

## Cómo abrir SPATpro

Es un programa de 32 bits que necesita el MATLAB Runtime v81 (R2013a, 32 bits). Si en el PATH
aparecen antes otros MATLAB (R2023b, Runtime v95), falla con `Error in mclFreeStackTrace` o
`Undefined function or variable 'matlabrc'`. Se abre así desde PowerShell:

```powershell
$v="C:\Program Files (x86)\MATLAB\MATLAB Compiler Runtime\v81"; $env:PATH="$v\runtime\win32;$v\bin\win32;"+((($env:PATH -split ';') | ? { $_ -notmatch 'MATLAB' }) -join ';'); Start-Process "C:\Program Files (x86)\SPATpro\SPATpro.exe" -WorkingDirectory "C:\Program Files (x86)\SPATpro"
```

## Notas sobre cómo calcula SPATpro

- La tabla del balance se calcula siempre a **10° de elevación**, no con la geometría real de la
  presa (34,9°). Las gráficas barren la elevación de 1° a 90°.
- La fila «Distance» muestra 42 191 km, pero las pérdidas en espacio libre corresponden a unos
  40 590 km, que es la distancia real a 10°. Ese número parece mal mostrado.
- Supone una temperatura de ruido de **310 K** en recepción. Para fijar un G/T, la ganancia de
  recepción se calcula como G = G/T + 10·log₁₀(310) = G/T + 24,9 dB.
- La fila «Es/No» es C/N₀ − 10·log(bit rate), o sea Eb/N₀ (sus gráficas la llaman así), pero la
  compara con la Es/N₀ que necesita la modulación. Con QPSK el margen sale unos 3 dB más
  pesimista de lo que es.
- **La tabla y las gráficas ignoran Additional Data** (lluvia, nubes y humedad; ver sim2). Probado el
  14-12-2026: con lluvia 0, 28,3 y humedad 0 o 50 %, «Atm. Losses» de subida sigue en 1,2496 dB,
  mientras que un cambio de potencia sí se refleja en la tabla. La atenuación por lluvia solo se
  calcula en las capas 1 y 2 (ITU-R P.618 con `itur`).
- Modulación sin codificación de canal. No es comparable con el margen de DVB-RCS2 de la capa 1,
  que usa turbocódigo.

## sim1_cielo_claro

Fecha: 14-12-2026. Cielo claro, con el G/T del satélite igualado al de `parametros.yaml`.

Cada archivo está en `.fig` (original de SPATpro) y en `.png` (para la memoria).

| Archivo | Contenido |
|---|---|
| `tabla_balance_10deg` | Tabla del balance de subida y bajada a 10° de elevación |
| `cn0_vs_elevacion` | C/N₀ de subida y de bajada frente a la elevación (1°–90°) |
| `ebn0_vs_elevacion` | Eb/N₀ de subida y de bajada frente a la elevación |
| `margen_vs_elevacion` | Margen de subida y de bajada frente a la elevación |

Las tres gráficas se exportaron a PNG con MATLAB (`exportgraphics`). La tabla no se puede
exportar así (MATLAB no incluye las tablas de interfaz), y su PNG está dibujado con matplotlib a
partir de los datos guardados en el `.fig`: mismos números, distinto aspecto.

**Entradas**

| Parámetro | Satélite (bajada) | Estación de la presa (subida) |
|---|---|---|
| Tx Output Power | 100 W (provisional) | 3 W |
| Tx Antenna Gain | 30 dB (provisional) | 43,3 dBi |
| Rx Antenna Gain | 20,9 dB (→ G/T = −4,0 dB/K) | 41,8 dBi |
| Antenna 3dB angle | 1° | 1,2° |
| Antenna Depol. | 0° | 0° |
| Frecuencia | 11 700 MHz | 14 250 MHz |
| Equipment loss | 0 dB | 0 dB |
| Data rate | 85 333 bit/s | 85 333 bit/s |
| BER | 1e-6 | 1e-6 |
| Modulación | QPSK | QPSK |

Lluvia, agua líquida de nubes y humedad relativa: 0. La bajada lleva valores provisionales del
satélite: sus resultados no valen.

**Resultados de la subida y comparación con la capa 1**

| | SPATpro | Capa 1 (Python) |
|---|---|---|
| PIRE | 48,07 dBW | 48,03 dBW |
| Pérdidas en espacio libre a 10° | 207,69 dB | 207,69 dB |
| Pérdidas atmosféricas en cielo claro a 10° | 1,25 dB | no se cuentan |
| C/N₀ a 10° | 63,72 dB-Hz | 64,94 dB-Hz (63,69 restando los gases) |
| C/N₀ a 35° (≈ elevación real) | 65,19 dB-Hz | 65,47 dB-Hz a 34,9° |
| Margen a 10° | 0,86 dB (QPSK sin codificar) | 12,4 dB (QPSK 1/3 DVB-RCS2) |

La capa 1 coincide con SPATpro. La única diferencia es la atenuación de gases en cielo claro
(0,3 dB a la elevación real), que la capa 1 deja fuera.

## sim2_prueba_lluvia

Fecha: 14-12-2026. Mismas entradas que sim1, pero con **lluvia 28,3 mm/h** (la del 0,01 % del
tiempo en la presa, escenario 2; con las coordenadas definitivas de la presa sale 28,1, sin
efecto en la prueba) y **humedad relativa 50 %**.

Los cuatro `.fig` (tabla, C/N₀, Eb/N₀ y margen) son **idénticos a los de sim1**: diferencia
máxima de 0,000 dB en todas las curvas y en todas las filas de la tabla. Esto confirma que SPATpro
no usa la lluvia ni la humedad, ni en la tabla ni en las gráficas. Se guardan solo como prueba de
esa limitación; no tienen PNG porque las figuras son las mismas que las de sim1.

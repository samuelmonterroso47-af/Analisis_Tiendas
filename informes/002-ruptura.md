# 002 - Ruptura: informe de la prueba

## 1. Regla y parámetros (congelados antes del examen)
- **Compra** en la apertura del día siguiente a un cierre por encima del máximo de los 55 días
  anteriores. **Vende** en la apertura siguiente a un cierre por debajo del mínimo de los 20
  anteriores. El día que rompe no cuenta dentro del canal.
- Parámetros: entrada 55, salida 20, stop 20% (stop: orden que vende sola si el precio cae hasta ahí).
- **Combinaciones probadas: 1.** No se ha optimizado nada; en el ajuste solo se mide.
- **A, señal pura:** 25% del capital inicial a cada moneda, todo dentro o todo fuera; cada moneda
  reinvierte solo su parte.
- **B, con límites (la que se juzga):** una sola cuenta. Cada operación arriesga como máximo el 1%
  de la cuenta, costes incluidos, lo que equivale a invertir un 5% aproximado por posición.
- **MANTENER:** comprar y aguantar, mismo reparto, fechas y costes.
- Capital de 10.000 USDT al empezar cada tramo. Los dos tramos son independientes.

### Decisiones de interpretación, tomadas antes del examen
1. Una ruptura en la última vela previa a un tramo permite entrar en su primera apertura. Nunca se
   hereda una posición.
2. Señal nueva tras un stop: cualquier cierre posterior que vuelva a superar el máximo de 55 días.
3. Límite diario (3%): se mide desde el cierre de ayer (00:00 UTC), incluido el peor momento del
   día. Impide entradas nuevas hasta mañana, pero no cierra lo abierto. Como la estrategia solo
   compra en la apertura, este freno solo cambia algo si la pérdida ya existe en la apertura.
4. Límite de caída (15%): se mide desde el mayor cierre de la cuenta, incluidas ganancias aún no
   cobradas, y se vigila durante el día suponiendo que todas las monedas tocan su mínimo a la vez.
   Al saltar, cierra todo y **B no vuelve a operar en ese tramo**, porque reactivarla es decisión
   del dueño.
5. MANTENER compra cada moneda el primer día en que la estrategia podría operarla. Antes, el dinero
   de esa moneda espera sin invertir (SOL, hasta el 2020-10-06).
6. Lo que siga abierto al acabar un tramo se vende al último cierre, con costes, y cuenta como
   operación.

## 2. Datos
- Origen: velas diarias públicas de Binance al contado, `datos/*USDT_1d.csv`.
- Fechas: 2020-01-01 a 2026-12-31 (SOL desde 2020-08-11). Sin huecos, repetidas ni velas incoherentes.
- Corte común: 70% de 2.557 días naturales = 1.789. El ajuste acaba el 2024-11-23 y el examen
  empieza el **2024-11-24**. El ajuste opera desde el 2020-02-26, al necesitar 55 velas previas.

## 3. Costes por lado
- Comisión 0,10%: **SUPUESTO** hasta confirmar la tarifa de la cuenta.
- Deslizamiento 0,05%: **SUPUESTO**. Es el mismo en los stops y en las ventas por límite, lo que
  puede ser optimista en caídas bruscas.

## 4. Comprobaciones del código, solo con el ajuste
- Las operaciones de A coinciden en fechas y ganancia con una segunda versión escrita aparte.
- Recortar los datos futuros no cambia ninguna señal pasada en los cortes probados.
- En B, el riesgo de cada operación no pasa del 1% al entrar y los stops saltan cuando toca.
- Con umbrales más bajos a propósito, el límite de caída cierra todo y el diario avisa.

## 5. Ajuste: 2020-02-26 a 2024-11-23 (1733 días)

| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima | Operaciones | Aciertos | Cerradas por fin de tramo |
|---|---|---:|---:|---:|---:|---:|---:|
| A | CONJUNTO | 448463.57 | 4484.64% | -51.17% | 44 | 23/44 (52.3%) | 4 |
| A | BTC | 10817.27 | 432.69% | -47.52% | 12 | 7/12 (58.3%) | 1 |
| A | ETH | 19188.17 | 767.53% | -63.90% | 12 | 6/12 (50.0%) | 1 |
| A | SOL | 372175.33 | 14887.01% | -55.17% | 9 | 6/9 (66.7%) | 1 |
| A | BNB | 46282.79 | 1851.31% | -61.84% | 11 | 4/11 (36.4%) | 1 |
| B | CONJUNTO | 5912.93 | 59.13% | -15.07% | 10 | 7/10 (70.0%) | 0 |
| B | BTC | 1334.78 | 13.35% | -3.61% | 2 | 2/2 (100.0%) | 0 |
| B | ETH | 1273.92 | 12.74% | -4.85% | 2 | 2/2 (100.0%) | 0 |
| B | SOL | 967.36 | 9.67% | -2.93% | 2 | 1/2 (50.0%) | 0 |
| B | BNB | 2336.86 | 23.37% | -13.73% | 4 | 2/4 (50.0%) | 0 |
| MANTENER | CONJUNTO | 370030.90 | 3700.31% | -85.50% | 4 | 4/4 (100.0%) | 4 |
| MANTENER | BTC | 23631.07 | 945.24% | -76.63% | 1 | 1/1 (100.0%) | 1 |
| MANTENER | ETH | 31794.23 | 1271.77% | -79.30% | 1 | 1/1 (100.0%) | 1 |
| MANTENER | SOL | 237368.68 | 9494.75% | -96.27% | 1 | 1/1 (100.0%) | 1 |
| MANTENER | BNB | 77236.92 | 3089.48% | -70.86% | 1 | 1/1 (100.0%) | 1 |

B: dinero invertido de media 2.49% de la cuenta; peor día -12.15%; peor caída desde máximo -15.07% (peor caso, con los mínimos del día).

Saltos de límites de cuenta en B (3% diario y 15% de caída): 

- 2020-09-03: límite diario: sin entradas nuevas hasta mañana
- 2021-01-10: límite diario: sin entradas nuevas hasta mañana
- 2021-01-11: límite diario: sin entradas nuevas hasta mañana
- 2021-01-15: límite diario: sin entradas nuevas hasta mañana
- 2021-01-21: límite diario: sin entradas nuevas hasta mañana
- 2021-02-07: límite diario: sin entradas nuevas hasta mañana
- 2021-02-15: límite diario: sin entradas nuevas hasta mañana
- 2021-02-20: límite diario: sin entradas nuevas hasta mañana
- 2021-02-22: límite diario: sin entradas nuevas hasta mañana
- 2021-02-23: límite de caída: todo cerrado hasta el fin del tramo
- 2021-02-23: límite diario: sin entradas nuevas hasta mañana

Stops del 20% en B (riesgo del 1% por operación): 

- 2020-09-21 BNB: stop, -102.44 USDT (-1.00% de la cuenta al entrar)
- 2020-11-26 BNB: stop, -105.56 USDT (-1.00% de la cuenta al entrar)
- 2021-01-22 SOL: stop, -120.66 USDT (-1.00% de la cuenta al entrar)

En el ajuste, B solo operó hasta el 2021-02-23. Ese día saltó el límite de caída y quedó parada el
resto del tramo. Por eso no mide los años 2022 a 2024. Las cuatro operaciones que cerró ese límite
ganaron 5.997,44 USDT, más que toda la ganancia de B (5.912,93 USDT).

## 6. Examen, ejecutado una sola vez: 2024-11-24 a 2026-12-31 (768 días)

| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima | Operaciones | Aciertos | Cerradas por fin de tramo |
|---|---|---:|---:|---:|---:|---:|---:|
| A | CONJUNTO | -1710.54 | -17.11% | -25.23% | 24 | 7/24 (29.2%) | 0 |
| A | BTC | -783.62 | -31.34% | -32.33% | 8 | 2/8 (25.0%) | 0 |
| A | ETH | 573.33 | 22.93% | -22.23% | 5 | 2/5 (40.0%) | 0 |
| A | SOL | -1228.70 | -49.15% | -54.47% | 5 | 1/5 (20.0%) | 0 |
| A | BNB | -271.55 | -10.86% | -47.35% | 6 | 2/6 (33.3%) | 0 |
| B | CONJUNTO | -371.08 | -3.71% | -5.89% | 25 | 7/25 (28.0%) | 0 |
| B | BTC | -172.49 | -1.72% | -1.86% | 8 | 2/8 (25.0%) | 0 |
| B | ETH | 135.54 | 1.36% | -1.50% | 5 | 2/5 (40.0%) | 0 |
| B | SOL | -317.49 | -3.17% | -3.73% | 6 | 1/6 (16.7%) | 0 |
| B | BNB | -16.64 | -0.17% | -3.80% | 6 | 2/6 (33.3%) | 0 |
| MANTENER | CONJUNTO | -5203.59 | -52.04% | -68.96% | 4 | 0/4 (0.0%) | 4 |
| MANTENER | BTC | -1239.79 | -49.59% | -65.44% | 1 | 0/1 (0.0%) | 1 |
| MANTENER | ETH | -1325.23 | -53.01% | -72.48% | 1 | 0/1 (0.0%) | 1 |
| MANTENER | SOL | -1915.15 | -76.61% | -79.31% | 1 | 0/1 (0.0%) | 1 |
| MANTENER | BNB | -723.41 | -28.94% | -67.48% | 1 | 0/1 (0.0%) | 1 |

B: dinero invertido de media 6.77% de la cuenta; peor día -2.68%; peor caída desde máximo -5.93% (peor caso, con los mínimos del día).

Saltos de límites de cuenta en B (3% diario y 15% de caída): ninguno.

Stops del 20% en B (riesgo del 1% por operación): 

- 2025-02-02 SOL: stop, -99.49 USDT (-1.00% de la cuenta al entrar)
- 2025-08-02 SOL: stop, -98.90 USDT (-1.00% de la cuenta al entrar)
- 2026-01-31 BNB: stop, -98.92 USDT (-1.00% de la cuenta al entrar)
- 2026-06-02 SOL: stop, -97.59 USDT (-1.00% de la cuenta al entrar)

## 7. Lectura de las cifras
- **El examen sale mal: B pierde un 3,71% y A un 17,11%.** Comprar y aguantar pierde un 52,04%.
- B pierde menos que comprar y aguantar, pero con una media del 6,77% de la cuenta invertida. Con tan
  poco dinero en juego, perder menos no demuestra ventaja. En este tramo, no operar habría perdido 0.
- Aciertos de B: del 70,0% en el ajuste (10 operaciones) al 28,0% en el examen (25). Son muestras
  pequeñas.
- La señal A ganó a comprar y aguantar en el ajuste gracias a SOL. En BTC, ETH y BNB ganó menos.

Notas sobre las tablas:
- La caída máxima usa los cierres diarios. La "peor caída" de B incluye los mínimos del día.
- Por moneda, los porcentajes de A y MANTENER son sobre sus 2.500 USDT; los de B, sobre los 10.000
  de la cuenta común.
- No se incluyen impuestos ni intereses del dinero parado.

## 8. Repetir la prueba
Desde la raíz del proyecto, sin instalar nada:

```
python3 estrategias/002-ruptura.py --datos datos --limites limites.json --comision 0.001 --deslizamiento 0.0005 --capital 10000 --tramo ambos --csv informes/002-operaciones.csv
```

Sin `--tramo` solo se ejecuta el ajuste. Operaciones de las tres versiones y los dos tramos:
`informes/002-operaciones.csv`.

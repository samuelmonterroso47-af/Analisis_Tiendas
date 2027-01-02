# 005 - Cambio de mes: informe de la prueba

## Parámetros congelados (anotados antes de ejecutar el examen)
- Entrada en la apertura del último día natural del mes; salida en la
  apertura del día 4 del mes siguiente (UTC). BTC, ETH, SOL y BNB a la vez.
- B: stop 10% bajo la entrada; riesgo 0,25% de la cuenta por moneda (1% la
  cesta). Pérdida diaria (3%) y caída máxima (15%) leídas de limites.json.
- Comisión 0,10% y deslizamiento 0,05% por lado. Capital 10.000 USDT.
- Corte: ajuste hasta 2024-11-23; examen de 2024-11-24 a 2026-12-31.
- Huella (sha256) del código congelado: `4aa8da2512154fe70b7dfba1ac1437df300e8889fa8f8705b9fa3bfc082805ce`

## Regla probada
Se compran las cuatro monedas el último día de cada mes y se venden el día 4
del siguiente: cuatro velas completas. Solo decide el calendario.

- **A, señal pura:** 25% del capital de ese momento a cada moneda, sin stop ni
  límites. Solo para comparar con MANTENER.
- **B, con límites:** la que se juzga. Stop (venta automática si el precio cae
  un 10%), tamaño por riesgo y límites de cuenta.
- **MANTENER:** comprar y aguantar las cuatro, 25% del capital inicial cada una.

Combinaciones de parámetros probadas: 1, la fijada en la idea. En el ajuste
solo se midió, no se optimizó. El examen se ejecutó una sola vez.

## Datos
- Origen: velas diarias públicas de Binance guardadas en datos/, hora UTC.
- BTC, ETH y BNB: 2.557 velas, de 2020-01-01 a 2026-12-31. SOL: 2.334 velas,
  desde 2020-08-11. Sin huecos, repetidas ni velas incoherentes. El script
  ignora cualquier vela posterior a 2026-12-31.
- Ajuste: 2020-01-01 a 2024-11-23, 58 cambios de mes (SOL, 51).
- Examen: 2024-11-24 a 2026-12-31, 25 cambios de mes. El del 2026-12-31 se
  omite porque su salida cae fuera del tramo.

## Costes
- Comisión 0,10% por lado: **SUPUESTO** (tarifa estándar, cuenta sin confirmar).
- Deslizamiento 0,05% por lado: **SUPUESTO**.
- Se restan al entrar y al salir en todas las versiones, MANTENER incluida.

## Resultados: AJUSTE: 2020-01-01 a 2024-11-23 (1789 días)

Ventanas: 58; primera entrada 2020-01-31, última salida 2024-11-04.

| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima | Meses | Meses con ganancia | Compras | Compras con ganancia | Media neta por compra |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | CONJUNTO | 10970.70 | 109.71% | -43.93% | 58 | 25/58 (43.1%) | 225 | 105/225 (46.7%) | 1.641% |
| A | BTC | -2050.62 | -20.51% | -36.35% | 58 | 25/58 (43.1%) | 58 | 25/58 (43.1%) | -0.046% |
| A | ETH | 2998.50 | 29.98% | -27.50% | 58 | 31/58 (53.4%) | 58 | 31/58 (53.4%) | 2.022% |
| A | SOL | 8432.17 | 84.32% | -20.28% | 51 | 25/51 (49.0%) | 51 | 25/51 (49.0%) | 3.777% |
| A | BNB | 1590.65 | 15.91% | -22.88% | 58 | 24/58 (41.4%) | 58 | 24/58 (41.4%) | 1.070% |
| B | CONJUNTO | 778.17 | 7.78% | -5.53% | 58 | 24/58 (41.4%) | 225 | 101/225 (44.9%) | 1.394% |
| B | BTC | -39.62 | -0.40% | -1.83% | 58 | 25/58 (43.1%) | 58 | 25/58 (43.1%) | -0.186% |
| B | ETH | 243.33 | 2.43% | -1.79% | 58 | 30/58 (51.7%) | 58 | 30/58 (51.7%) | 1.707% |
| B | SOL | 484.99 | 4.85% | -1.65% | 51 | 23/51 (45.1%) | 51 | 23/51 (45.1%) | 3.702% |
| B | BNB | 89.46 | 0.89% | -1.40% | 58 | 23/58 (39.7%) | 58 | 23/58 (39.7%) | 0.633% |
| MANTENER | CONJUNTO | 430445.03 | 4304.45% | -82.08% | - | - | 4 | 4/4 (100.0%) | 4304.450% |
| MANTENER | BTC | 31334.81 | 1253.39% | -76.63% | - | - | 1 | 1/1 (100.0%) | 1253.392% |
| MANTENER | ETH | 62995.19 | 2519.81% | -79.30% | - | - | 1 | 1/1 (100.0%) | 2519.808% |
| MANTENER | SOL | 220417.96 | 8816.72% | -96.27% | - | - | 1 | 1/1 (100.0%) | 8816.718% |
| MANTENER | BNB | 115697.07 | 4627.88% | -70.86% | - | - | 1 | 1/1 (100.0%) | 4627.883% |

| Versión | Comisiones (USDT) | Deslizamiento (USDT) | Total costes | Ganancia neta | Ganancia si costaran cero | Diferencia |
|---|---:|---:|---:|---:|---:|---:|
| A | 2824.75 | 1412.38 | 4237.13 | 10970.70 | 14827.41 | 3856.71 |
| B | 120.58 | 60.29 | 180.86 | 778.17 | 978.75 | 200.58 |
| MANTENER | 450.88 | 225.55 | 676.42 | 430445.03 | 431768.35 | 1323.32 |

- A: dinero invertido de media 12.58% de la cuenta; peor día -16.12% y peor caída -45.05% con los mínimos del día.
  - Tres mejores meses (por entrada): 2021-09-30 +5015.96; 2021-05-31 +4329.15; 2021-08-31 +3565.72. Suman +12910.83 USDT.
  - Tres peores meses (por entrada): 2022-05-31 -4020.00; 2024-07-31 -3868.16; 2024-09-30 -2655.95. Suman -10544.11 USDT.
  - Ganancia sin los tres mejores (resta simple): -1940.13 USDT.
- B: dinero invertido de media 1.17% de la cuenta; peor día -1.03% y peor caída -5.70% con los mínimos del día.
  - Tres mejores meses (por entrada): 2021-05-31 +254.10; 2020-12-31 +226.93; 2021-09-30 +213.08. Suman +694.11 USDT.
  - Tres peores meses (por entrada): 2024-07-31 -106.59; 2024-09-30 -102.68; 2020-08-31 -100.93. Suman -310.21 USDT.
  - Ganancia sin los tres mejores (resta simple): 84.06 USDT.

Límites de cuenta en B: no saltó ninguno

Stops en B: 27, en 14 meses; suman -731.72 USDT
- 2020-09-02 SOL: stop, -25.23 USDT (-0.25% de la cuenta al entrar)
- 2020-09-03 BTC: stop, -25.23 USDT (-0.25% de la cuenta al entrar)
- 2020-09-03 ETH: stop, -25.23 USDT (-0.25% de la cuenta al entrar)
- 2020-09-03 BNB: stop, -25.23 USDT (-0.25% de la cuenta al entrar)
- 2020-10-01 SOL: stop, -24.98 USDT (-0.25% de la cuenta al entrar)
- 2020-10-02 BNB: stop, -24.98 USDT (-0.25% de la cuenta al entrar)
- 2021-02-28 ETH: stop, -26.01 USDT (-0.25% de la cuenta al entrar)
- 2021-02-28 SOL: stop, -26.01 USDT (-0.25% de la cuenta al entrar)
- 2021-02-28 BNB: stop, -26.01 USDT (-0.25% de la cuenta al entrar)
- 2021-08-03 BTC: stop, -26.98 USDT (-0.25% de la cuenta al entrar)
- 2021-12-03 BTC: stop, -28.19 USDT (-0.25% de la cuenta al entrar)
- 2022-04-30 SOL: stop, -28.52 USDT (-0.25% de la cuenta al entrar)
- 2022-06-01 ETH: stop, -28.40 USDT (-0.25% de la cuenta al entrar)
- 2022-06-01 SOL: stop, -28.40 USDT (-0.25% de la cuenta al entrar)
- 2022-08-03 SOL: stop, -28.09 USDT (-0.25% de la cuenta al entrar)
- 2023-03-03 SOL: stop, -28.27 USDT (-0.25% de la cuenta al entrar)
- 2024-01-03 SOL: stop, -28.26 USDT (-0.25% de la cuenta al entrar)
- 2024-04-03 BNB: stop, -28.19 USDT (-0.25% de la cuenta al entrar)
- 2024-04-30 SOL: stop, -28.01 USDT (-0.25% de la cuenta al entrar)
- 2024-05-01 BTC: stop, -28.01 USDT (-0.25% de la cuenta al entrar)
- 2024-05-01 ETH: stop, -28.01 USDT (-0.25% de la cuenta al entrar)
- 2024-08-01 SOL: stop, -27.77 USDT (-0.25% de la cuenta al entrar)
- 2024-08-03 ETH: stop, -27.77 USDT (-0.25% de la cuenta al entrar)
- 2024-08-03 BNB: stop, -27.77 USDT (-0.25% de la cuenta al entrar)
- 2024-10-01 SOL: stop, -27.38 USDT (-0.25% de la cuenta al entrar)
- 2024-10-02 ETH: stop, -27.38 USDT (-0.25% de la cuenta al entrar)
- 2024-10-02 BNB: stop, -27.38 USDT (-0.25% de la cuenta al entrar)

## Resultados: EXAMEN: 2024-11-24 a 2026-12-31 (768 días)

Ventanas: 25; primera entrada 2024-11-30, última salida 2026-12-04.

| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima | Meses | Meses con ganancia | Compras | Compras con ganancia | Media neta por compra |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | CONJUNTO | -1918.62 | -19.19% | -30.48% | 25 | 14/25 (56.0%) | 100 | 54/100 (54.0%) | -0.677% |
| A | BTC | -241.62 | -2.42% | -5.45% | 25 | 15/25 (60.0%) | 25 | 15/25 (60.0%) | -0.360% |
| A | ETH | -440.42 | -4.40% | -8.39% | 25 | 17/25 (68.0%) | 25 | 17/25 (68.0%) | -0.550% |
| A | SOL | -687.85 | -6.88% | -13.69% | 25 | 11/25 (44.0%) | 25 | 11/25 (44.0%) | -1.000% |
| A | BNB | -548.74 | -5.49% | -9.42% | 25 | 11/25 (44.0%) | 25 | 11/25 (44.0%) | -0.800% |
| B | CONJUNTO | -189.71 | -1.90% | -2.65% | 25 | 14/25 (56.0%) | 100 | 54/100 (54.0%) | -0.768% |
| B | BTC | -25.86 | -0.26% | -0.43% | 25 | 15/25 (60.0%) | 25 | 15/25 (60.0%) | -0.415% |
| B | ETH | -41.36 | -0.41% | -0.70% | 25 | 17/25 (68.0%) | 25 | 17/25 (68.0%) | -0.667% |
| B | SOL | -79.88 | -0.80% | -1.34% | 25 | 11/25 (44.0%) | 25 | 11/25 (44.0%) | -1.301% |
| B | BNB | -42.61 | -0.43% | -0.86% | 25 | 11/25 (44.0%) | 25 | 11/25 (44.0%) | -0.690% |
| MANTENER | CONJUNTO | -5203.59 | -52.04% | -68.96% | - | - | 4 | 0/4 (0.0%) | -52.036% |
| MANTENER | BTC | -1239.79 | -49.59% | -65.44% | - | - | 1 | 0/1 (0.0%) | -49.592% |
| MANTENER | ETH | -1325.23 | -53.01% | -72.48% | - | - | 1 | 0/1 (0.0%) | -53.009% |
| MANTENER | SOL | -1915.15 | -76.61% | -79.31% | - | - | 1 | 0/1 (0.0%) | -76.606% |
| MANTENER | BNB | -723.41 | -28.94% | -67.48% | - | - | 1 | 0/1 (0.0%) | -28.936% |

| Versión | Comisiones (USDT) | Deslizamiento (USDT) | Total costes | Ganancia neta | Ganancia si costaran cero | Diferencia |
|---|---:|---:|---:|---:|---:|---:|
| A | 467.51 | 233.76 | 701.27 | -1918.62 | -1289.21 | 629.41 |
| B | 48.35 | 24.17 | 72.52 | -189.71 | -123.09 | 66.62 |
| MANTENER | 14.79 | 7.39 | 22.19 | -5203.59 | -5189.18 | 14.41 |

- A: dinero invertido de media 13.02% de la cuenta; peor día -16.21% y peor caída -32.51% con los mínimos del día.
  - Tres mejores meses (por entrada): 2025-09-30 +872.48; 2024-12-31 +688.69; 2025-11-30 +479.52. Suman +2040.70 USDT.
  - Tres peores meses (por entrada): 2026-01-31 -1485.72; 2026-05-31 -1188.69; 2025-01-31 -916.23. Suman -3590.64 USDT.
  - Ganancia sin los tres mejores (resta simple): -3959.32 USDT.
- B: dinero invertido de media 1.13% de la cuenta; peor día -1.18% y peor caída -2.79% con los mínimos del día.
  - Tres mejores meses (por entrada): 2025-09-30 +90.89; 2024-12-31 +66.35; 2026-06-30 +56.91. Suman +214.14 USDT.
  - Tres peores meses (por entrada): 2025-01-31 -100.66; 2026-01-31 -99.87; 2026-05-31 -99.25. Suman -299.79 USDT.
  - Ganancia sin los tres mejores (resta simple): -403.85 USDT.

Límites de cuenta en B: no saltó ninguno

Stops en B: 22, en 9 meses; suman -548.33 USDT
- 2024-12-03 SOL: stop, -25.00 USDT (-0.25% de la cuenta al entrar)
- 2025-02-01 SOL: stop, -25.17 USDT (-0.25% de la cuenta al entrar)
- 2025-02-02 ETH: stop, -25.17 USDT (-0.25% de la cuenta al entrar)
- 2025-02-02 BNB: stop, -25.17 USDT (-0.25% de la cuenta al entrar)
- 2025-02-03 BTC: stop, -25.17 USDT (-0.25% de la cuenta al entrar)
- 2025-02-28 ETH: stop, -24.91 USDT (-0.25% de la cuenta al entrar)
- 2025-04-03 SOL: stop, -24.85 USDT (-0.25% de la cuenta al entrar)
- 2025-08-01 SOL: stop, -24.84 USDT (-0.25% de la cuenta al entrar)
- 2025-08-02 ETH: stop, -24.84 USDT (-0.25% de la cuenta al entrar)
- 2025-11-03 SOL: stop, -24.92 USDT (-0.25% de la cuenta al entrar)
- 2025-11-03 BNB: stop, -24.92 USDT (-0.25% de la cuenta al entrar)
- 2026-01-31 BTC: stop, -24.97 USDT (-0.25% de la cuenta al entrar)
- 2026-01-31 ETH: stop, -24.97 USDT (-0.25% de la cuenta al entrar)
- 2026-01-31 SOL: stop, -24.97 USDT (-0.25% de la cuenta al entrar)
- 2026-01-31 BNB: stop, -24.97 USDT (-0.25% de la cuenta al entrar)
- 2026-06-02 BTC: stop, -24.81 USDT (-0.25% de la cuenta al entrar)
- 2026-06-02 SOL: stop, -24.81 USDT (-0.25% de la cuenta al entrar)
- 2026-06-02 BNB: stop, -24.81 USDT (-0.25% de la cuenta al entrar)
- 2026-06-03 ETH: stop, -24.81 USDT (-0.25% de la cuenta al entrar)
- 2026-12-03 BTC: stop, -24.75 USDT (-0.25% de la cuenta al entrar)
- 2026-12-03 ETH: stop, -24.75 USDT (-0.25% de la cuenta al entrar)
- 2026-12-03 SOL: stop, -24.75 USDT (-0.25% de la cuenta al entrar)

Cada tramo empieza con 10.000 USDT. En A y B, el porcentaje y la caída por
moneda son su aportación sobre la cuenta entera; en MANTENER, sobre sus 2.500
USDT. La caída máxima de las tablas usa cierres diarios. "Meses" cuenta la
cesta como una operación; "Compras" cuenta cada moneda por separado.

## Lectura de las cifras
- **B, la que se juzga:** gana 7,78% en el ajuste y pierde 1,90% en el examen.
  El signo cambia de un tramo a otro.
- **Costes:** no explican la pérdida del examen. Con costes cero, B habría
  perdido 123,09 USDT en vez de 189,71, y A 1.289,21 en vez de 1.918,62.
- **Aciertos del examen:** B gana en 14 de 25 meses, pero pierde más en los
  malos que lo que gana en los buenos. Las cuatro monedas restan.
- **Stops en B:** en el ajuste, 27 stops suman -731.72 USDT y las otras 198 salidas, +1509.90. En el examen,
  22 stops suman -548.33 USDT y las otras 78 salidas, +358.62.
- **Concentración:** en el ajuste, tres meses suman 694,11 de los 778,17 USDT
  de B. SOL aporta 484,99. En A, sin sus tres mejores meses el resultado sería
  negativo (-1.940,13, resta simple).
- **Frente a comprar y aguantar:** A gana mucho menos en el ajuste (109,71%
  contra 4.304,45%) y pierde menos en el examen (-19,19% contra -52,04%). A
  tuvo invertido de media el 13,02% de la cuenta en el examen y B el 1,13%:
  perder menos que MANTENER no demuestra por sí solo una ventaja.
- **Límites de cuenta:** el diario del 3% y el de caída del 15% no saltaron en
  ningún tramo.

## Interpretaciones y dudas
- **Comparación con el azar: no hecha aquí.** La idea la fija, pero en las
  anteriores la hizo el abogado. La función `simular` acepta cualquier lista
  de ventanas {entrada: salida} para poder repetirla con las mismas reglas.
- **Número de meses:** la idea preveía 24 y caben 25, del 2024-11-30 al
  2026-11-30. Se cumple la regla escrita: caben la entrada y la salida.
- **MANTENER:** "mismas fechas" se lee como el tramo entero, no desde la
  primera compra de la estrategia. En el examen da lo mismo que en 003. En el
  ajuste empieza el 2020-01-01, así que no es comparable con el de 003. SOL se
  compra en su primera vela, 2020-08-11; hasta entonces su parte es efectivo.
- **Stop:** 10% bajo el precio de entrada con deslizamiento incluido. Se supone
  ejecutado a su precio menos el deslizamiento; en un desplome puede ser peor.
- **Límite diario:** impide compras nuevas, no cierra lo abierto. Al comprar no
  hay nada abierto, así que con esta regla nunca puede bloquear una entrada.
- **Límite de caída:** dejaría la cuenta cerrada hasta el final del tramo.

## Comprobaciones hechas en el ajuste, antes del examen
- Ventanas, número de compras, stops y ganancia final de A y B: iguales con un
  cálculo independiente en pandas.
- Alterar las velas posteriores a cuatro fechas no cambia nada anterior.
- Ninguna cesta de B perdió más del 1% de la cuenta al entrar.
- Con límites más estrictos puestos a propósito, los dos límites de cuenta
  saltan; con un hueco inventado, se sale a la apertura. Son pruebas del
  código, no resultados.

## Repetir la prueba
```
python3 estrategias/005-cambio-de-mes.py --datos datos --comision 0.001 --deslizamiento 0.0005 --tramo ambos --csv informes/005-operaciones.csv
```
Tarda menos de un segundo. Las operaciones de A, B y MANTENER están en
informes/005-operaciones.csv.

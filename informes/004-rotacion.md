# Informe 004 - Rotación

## Congelado antes del examen
Escrito con el ajuste ya visto y el examen sin ejecutar.
SHA-256 del código: 2a530eb9159c0a098fb80b03360cd3735bbd04432c0d7c854bec0f3007d7adcd
- Ventana de 90 días, lunes, una sola moneda; stop del 20%; riesgo 1%, límite diario 3% y de caída 15% (leídos de limites.json).
- Combinaciones de parámetros probadas: 1. No se optimizó nada.
- Versión que se juzga: B. A y B-vende son informativas.

## Resultado de la versión B (la que se juzga)
| Tramo | B | Comprar y aguantar las cuatro | Solo BTC |
|---|---:|---:|---:|
| Ajuste (2020-04-06 a 2024-11-23) | +52,38% | +5152,43% | +1337,81% |
| Examen (2024-11-25 a 2026-12-31) | -4,93% | -52,15% | -49,71% |

- En el examen B pierde dinero, con 6 aciertos en 25 operaciones. Una sola operación (ETH, del 2025-06-30 al 2025-10-13) ganó 318,84 USDT; el resultado total fue -492,59 USDT.
- B cae menos que comprar y aguantar, pero solo tuvo invertido de media el 3,01% de la cuenta en el examen (5,48% en el ajuste). La diferencia no demuestra que la señal acierte.
- La comparación con el mismo dinero invertido es la versión A: en el examen perdió más que las cuatro monedas (-64,70% frente a -52,15%).
- En el ajuste, tres operaciones de B suman 4.482,70 de los 5.238,21 USDT ganados.

## Regla probada
Cada lunes se ordenan BTC, ETH, SOL y BNB por su subida en 90 días, con el cierre del domingo (UTC), y se compra la primera en la apertura del lunes si está en positivo. Si ninguna lo está, la cuenta queda en USDT. Si la primera no cambia, no se toca la posición.
- **A:** 100% del capital en la elegida, sin stop ni límites.
- **B:** stop un 20% bajo la entrada y tamaño para perder como máximo el 1% de la cuenta si salta, costes incluidos. Aplica los límites de limites.json.
- **B-vende:** como B, pero además vende al perder un 3% en el día. Se añadió antes del examen, solo como información.

## Datos
- Archivos datos/BTCUSDT_1d.csv, ETHUSDT_1d.csv, SOLUSDT_1d.csv y BNBUSDT_1d.csv: velas diarias en UTC, del 2020-01-01 al 2026-12-31. SOL empieza el 2020-08-11. El encargo los describe como datos públicos de Binance; aquí no se ha comprobado el origen.
- El script se detiene si hay huecos, días repetidos o velas incoherentes. No encontró ninguno.
- Corte común: el examen empieza el 2024-11-24 (70% de 2.557 días naturales) y se mide desde su primer lunes, el 2024-11-25. El ajuste se mide desde el 2020-04-06, primer lunes con 90 días de historia.
- El primer orden del examen usa los 90 días anteriores al corte, que ya eran conocidos ese día.

## Costes
Por lado, al entrar y al salir: comisión 0,10% (SUPUESTO) y deslizamiento 0,05% (SUPUESTO). La tabla de costes de cada tramo compara con la misma prueba sin costes; la diferencia incluye lo que ese dinero habría rendido.

## Cómo leer las tablas
- Cada tramo empieza con 10.000 USDT. La caída máxima usa cierres diarios; las cifras "con los mínimos del día" están debajo.
- En A y B, las filas por moneda reparten la ganancia en USDT. Su porcentaje y su caída encadenan solo los días en esa moneda. En A pueden tener signos distintos (ETH en el ajuste) porque la cuenta no tenía el mismo tamaño en todas las operaciones.
- En CUATRO, el porcentaje por moneda es sobre sus 2.500 USDT.
## Ajuste: 2020-04-06 a 2024-11-23 (1693 días)

| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima | Operaciones | Aciertos | Cerradas por fin de tramo |
|---|---|---:|---:|---:|---:|---:|---:|
| A | CONJUNTO | 537496.11 | 5374.96% | -80.68% | 42 | 19/42 (45.2%) | 1 |
| A | BTC | 63551.89 | 120.15% | -28.58% | 7 | 2/7 (28.6%) | 0 |
| A | ETH | -46593.74 | 73.67% | -42.79% | 8 | 5/8 (62.5%) | 0 |
| A | SOL | 676776.54 | 1737.92% | -56.17% | 12 | 6/12 (50.0%) | 1 |
| A | BNB | -156238.57 | -22.08% | -62.24% | 15 | 6/15 (40.0%) | 0 |
| B | CONJUNTO | 5238.21 | 52.38% | -12.37% | 46 | 22/46 (47.8%) | 1 |
| B | BTC | 667.08 | 6.32% | -2.39% | 7 | 2/7 (28.6%) | 0 |
| B | ETH | 397.63 | 4.29% | -2.85% | 8 | 5/8 (62.5%) | 0 |
| B | SOL | 4260.92 | 37.67% | -8.12% | 14 | 8/14 (57.1%) | 1 |
| B | BNB | -87.42 | -0.18% | -5.95% | 17 | 7/17 (41.2%) | 0 |
| B-vende | CONJUNTO | 3728.23 | 37.28% | -9.56% | 52 | 25/52 (48.1%) | 1 |
| CUATRO | CONJUNTO | 515243.47 | 5152.43% | -84.38% | 4 | 4/4 (100.0%) | 4 |
| CUATRO | BTC | 33445.29 | 1337.81% | -76.63% | 1 | 1/1 (100.0%) | 1 |
| CUATRO | ETH | 56784.87 | 2271.39% | -79.30% | 1 | 1/1 (100.0%) | 1 |
| CUATRO | SOL | 309082.24 | 12363.29% | -96.27% | 1 | 1/1 (100.0%) | 1 |
| CUATRO | BNB | 115931.06 | 4637.24% | -70.86% | 1 | 1/1 (100.0%) | 1 |
| BTC | CONJUNTO | 133781.17 | 1337.81% | -76.63% | 1 | 1/1 (100.0%) | 1 |

| Versión | Comisiones (USDT) | Deslizamiento (USDT) | Ganancia sin costes | Ganancia neta | Diferencia (puntos) |
|---|---:|---:|---:|---:|---:|
| A | 16873.06 | 8436.67 | 6110.15% | 5374.96% | 735.19 |
| B | 63.07 | 31.54 | 54.20% | 52.38% | 1.82 |
| B-vende | 66.28 | 33.14 | 39.01% | 37.28% | 1.73 |
| CUATRO | 535.76 | 268.01 | 5168.22% | 5152.43% | 15.78 |
| BTC | 153.92 | 76.99 | 1342.13% | 1337.81% | 4.32 |

Lunes en que salió elegida: BTC 28, ETH 28, SOL 80, BNB 52, USDT 54
A: invertido de media 77.67% de la cuenta; peor día -52.66% y peor caída -81.11% con los mínimos del día; las 3 mejores operaciones suman 733953.37 USDT.
B: invertido de media 5.48% de la cuenta; peor día -4.08% y peor caída -12.46% con los mínimos del día; las 3 mejores operaciones suman 4482.70 USDT.

Límites de cuenta en B: 
- 2021-02-20: pérdida diaria (-3.74% en el peor momento): sin compras nuevas hasta mañana
- 2021-09-07: pérdida diaria (-3.03% en el peor momento): sin compras nuevas hasta mañana
- 2021-12-04: pérdida diaria (-3.44% en el peor momento): sin compras nuevas hasta mañana
- 2024-01-03: pérdida diaria (-3.27% en el peor momento): sin compras nuevas hasta mañana
- 2024-03-05: pérdida diaria (-4.08% en el peor momento): sin compras nuevas hasta mañana

Stops en B: 7
- 2020-09-21 BNB: stop, -103.70 USDT (-1.00% de la cuenta al entrar)
- 2021-05-19 SOL: stop, -121.45 USDT (-1.00% de la cuenta al entrar)
- 2022-01-07 BNB: stop, -134.00 USDT (-1.00% de la cuenta al entrar)
- 2022-01-22 BNB: stop, -132.66 USDT (-1.00% de la cuenta al entrar)
- 2022-09-16 ETH: stop, -129.54 USDT (-1.00% de la cuenta al entrar)
- 2023-03-09 SOL: stop, -128.39 USDT (-1.00% de la cuenta al entrar)
- 2024-07-05 BNB: stop, -152.15 USDT (-1.00% de la cuenta al entrar)

## Examen: 2024-11-25 a 2026-12-31 (767 días)

| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima | Operaciones | Aciertos | Cerradas por fin de tramo |
|---|---|---:|---:|---:|---:|---:|---:|
| A | CONJUNTO | -6470.30 | -64.70% | -73.92% | 22 | 5/22 (22.7%) | 0 |
| A | BTC | -1427.95 | -24.17% | -30.29% | 7 | 2/7 (28.6%) | 0 |
| A | ETH | 3471.64 | 43.56% | -24.14% | 5 | 2/5 (40.0%) | 0 |
| A | SOL | -3190.00 | -38.39% | -38.39% | 7 | 1/7 (14.3%) | 0 |
| A | BNB | -5323.97 | -47.37% | -50.10% | 3 | 0/3 (0.0%) | 0 |
| B | CONJUNTO | -492.59 | -4.93% | -7.44% | 25 | 6/25 (24.0%) | 0 |
| B | BTC | -126.69 | -1.31% | -1.54% | 7 | 2/7 (28.6%) | 0 |
| B | ETH | 254.68 | 2.57% | -2.05% | 5 | 2/5 (40.0%) | 0 |
| B | SOL | -202.16 | -2.04% | -2.04% | 7 | 1/7 (14.3%) | 0 |
| B | BNB | -418.42 | -4.13% | -4.13% | 6 | 1/6 (16.7%) | 0 |
| B-vende | CONJUNTO | -492.59 | -4.93% | -7.44% | 25 | 6/25 (24.0%) | 0 |
| CUATRO | CONJUNTO | -5214.95 | -52.15% | -68.98% | 4 | 0/4 (0.0%) | 4 |
| CUATRO | BTC | -1242.72 | -49.71% | -65.44% | 1 | 0/1 (0.0%) | 1 |
| CUATRO | ETH | -1313.80 | -52.55% | -72.48% | 1 | 0/1 (0.0%) | 1 |
| CUATRO | SOL | -1910.16 | -76.41% | -79.31% | 1 | 0/1 (0.0%) | 1 |
| CUATRO | BNB | -748.27 | -29.93% | -67.48% | 1 | 0/1 (0.0%) | 1 |
| BTC | CONJUNTO | -4970.89 | -49.71% | -65.44% | 1 | 0/1 (0.0%) | 1 |

| Versión | Comisiones (USDT) | Deslizamiento (USDT) | Ganancia sin costes | Ganancia neta | Diferencia (puntos) |
|---|---:|---:|---:|---:|---:|
| A | 307.36 | 153.68 | -62.29% | -64.70% | 2.41 |
| B | 23.85 | 11.93 | -4.64% | -4.93% | 0.28 |
| B-vende | 23.85 | 11.93 | -4.64% | -4.93% | 0.28 |
| CUATRO | 14.78 | 7.39 | -52.01% | -52.15% | 0.14 |
| BTC | 15.02 | 7.51 | -49.56% | -49.71% | 0.15 |

Lunes en que salió elegida: BTC 18, ETH 21, SOL 12, BNB 12, USDT 47
A: invertido de media 57.50% de la cuenta; peor día -21.36% y peor caída -75.61% con los mínimos del día; las 3 mejores operaciones suman 5384.33 USDT.
B: invertido de media 3.01% de la cuenta; peor día -1.78% y peor caída -7.44% con los mínimos del día; las 3 mejores operaciones suman 397.88 USDT.

Límites de cuenta en B: no saltó ninguno

Stops en B: 6
- 2025-10-17 BNB: stop, -101.38 USDT (-1.00% de la cuenta al entrar)
- 2025-11-04 BNB: stop, -100.37 USDT (-1.00% de la cuenta al entrar)
- 2025-11-21 BNB: stop, -99.37 USDT (-1.00% de la cuenta al entrar)
- 2026-06-05 BNB: stop, -98.03 USDT (-1.00% de la cuenta al entrar)
- 2026-11-05 SOL: stop, -97.00 USDT (-1.00% de la cuenta al entrar)
- 2026-11-20 BTC: stop, -96.03 USDT (-1.00% de la cuenta al entrar)

## Interpretaciones adoptadas
- **Límite diario:** "se para todo hasta mañana" se entiende como no comprar, conservando lo que haya. Como solo se compra los lunes y los cinco saltos del ajuste fueron en otros días, no bloqueó ninguna compra. Si también se vendiera (B-vende), el ajuste bajaría de +52,38% a +37,28%; el examen no cambia.
- **Límite de caída del 15%:** se vigila con el mínimo del día frente al mejor cierre anterior. Si salta, no se vuelve a operar en el tramo. No saltó; lo más cerca fue -12,46% en el ajuste.
- **Riesgo del 1%:** se fija al entrar. Si la posición sube, el stop no se mueve y el tamaño no se toca, así que después puede perderse más del 1% de la cuenta en un día.
- **Stop:** tras saltar, si el lunes siguiente la moneda sigue primera, se vuelve a comprar.
- **SOL en comprar y aguantar:** su 25% espera en USDT hasta el primer lunes con 90 días de historia (2020-11-16).

## Limitaciones
- Las cuatro monedas se eligieron sabiendo que hoy siguen existiendo y son grandes, lo que favorece al ajuste.
- El examen es un solo periodo de unos dos años con 25 operaciones en B.
- El stop se ejecuta a su precio menos el deslizamiento; en una caída brusca podría ser peor.

## Comprobaciones antes del examen (solo ajuste)
- Una segunda versión independiente de A y B, sin los límites de cuenta, dio la misma ganancia y el mismo número de operaciones.
- Al borrar los datos posteriores en cinco fechas distintas, la cuenta de B hasta esas fechas no cambió.
- Con umbrales más estrictos de prueba, el límite de caída cerró la posición y detuvo las compras.

## Repetir la prueba
El examen ya se ejecutó una vez. Este comando solo reproduce las cifras; no sirve para volver a ajustar.
```
cd /home/user/Analisis_Tiendas
python3 estrategias/004-rotacion.py --datos datos --comision 0.001 --deslizamiento 0.0005 --tramo ambos --csv informes/004-operaciones.csv
```

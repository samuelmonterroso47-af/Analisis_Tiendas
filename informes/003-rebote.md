# 003 - Rebote: informe de la prueba

## Parámetros congelados (anotados antes de ejecutar el examen)
- Media de filtro 200 días; RSI de 2 días (Wilder) por debajo de 10; media
  de salida 5 días; stop 10%; riesgo por operación, pérdida diaria y caída
  máxima leídos de limites.json (1%, 3% y 15%).
- Comisión 0,10% y deslizamiento 0,05% por lado. Capital 10.000 USDT.
- Corte: ajuste hasta 2024-11-23, examen desde 2024-11-24.
- Huella (sha256) del código congelado: `5f305949297bc90a2e89ebb814cf2ab762b1d108ae212af8e463d791779731c7`

## Regla probada
Si el cierre está sobre su media de 200 días y el RSI de 2 días (indicador de
0 a 100 que mide si las últimas velas suben o bajan) está por debajo de 10, se
compra en la apertura siguiente. Se vende en la apertura posterior a un cierre
por encima de la media de 5 días.

- **A, señal pura:** 25% del capital inicial a cada moneda, todo dentro o todo
  fuera. Solo para comparar con MANTENER.
- **B, con límites:** la que se juzga. Stop al 10%, tamaño de riesgo 1% y
  límites de cuenta.
- **MANTENER:** comprar y aguantar las mismas monedas.

Combinaciones de parámetros probadas: 1, la fijada en la idea. Además se midió,
solo en el ajuste, otra lectura de "señal nueva tras un stop" (ver dudas). No
se usó para elegir nada. El examen se ejecutó una sola vez.

## Datos
- Origen: velas diarias públicas de Binance guardadas en datos/, hora UTC.
- BTC, ETH y BNB: 2.557 velas, de 2020-01-01 a 2026-12-31. SOL: 2.334 velas,
  desde 2020-08-11. Sin huecos, repetidas ni velas incoherentes.
- Corte común: 70% de los 2.557 días naturales. Ajuste hasta 2024-11-23;
  examen de 2024-11-24 a 2026-12-31.
- El ajuste empieza a operar el 2020-07-19 (SOL el 2021-02-27), cuando ya hay
  media de 200 días. MANTENER compra esas mismas fechas.

## Costes
- Comisión 0,10% por lado: **SUPUESTO** (tarifa estándar, cuenta sin confirmar).
- Deslizamiento 0,05% por lado: **SUPUESTO**.
- Se restan al entrar y al salir en todas las versiones, MANTENER incluida.

## Resultados: AJUSTE: 2020-07-19 a 2024-11-23 (1589 días)

| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima | Operaciones | Aciertos | Cerradas por fin de tramo |
|---|---|---:|---:|---:|---:|---:|---:|
| A | CONJUNTO | 1152.05 | 11.52% | -31.42% | 153 | 97/153 (63.4%) | 0 |
| A | BTC | 855.73 | 34.23% | -34.16% | 40 | 28/40 (70.0%) | 0 |
| A | ETH | -141.91 | -5.68% | -38.07% | 39 | 23/39 (59.0%) | 0 |
| A | SOL | 182.34 | 7.29% | -28.30% | 30 | 18/30 (60.0%) | 0 |
| A | BNB | 255.89 | 10.24% | -49.36% | 44 | 28/44 (63.6%) | 0 |
| B | CONJUNTO | -327.38 | -3.27% | -11.56% | 164 | 98/164 (59.8%) | 0 |
| B | BTC | 77.01 | 0.77% | -4.24% | 41 | 28/41 (68.3%) | 0 |
| B | ETH | -223.69 | -2.24% | -5.41% | 45 | 25/45 (55.6%) | 0 |
| B | SOL | -123.08 | -1.23% | -3.56% | 33 | 19/33 (57.6%) | 0 |
| B | BNB | -57.61 | -0.58% | -4.33% | 45 | 26/45 (57.8%) | 0 |
| MANTENER | CONJUNTO | 193709.98 | 1937.10% | -76.07% | 4 | 4/4 (100.0%) | 4 |
| MANTENER | BTC | 24047.61 | 961.90% | -76.63% | 1 | 1/1 (100.0%) | 1 |
| MANTENER | ETH | 33394.93 | 1335.80% | -79.30% | 1 | 1/1 (100.0%) | 1 |
| MANTENER | SOL | 44261.19 | 1770.45% | -96.27% | 1 | 1/1 (100.0%) | 1 |
| MANTENER | BNB | 92006.25 | 3680.25% | -70.86% | 1 | 1/1 (100.0%) | 1 |

| Versión | Comisiones pagadas | Deslizamiento | Total costes | Ganancia con costes | Ganancia si costaran cero | Media por operación, neta |
|---|---:|---:|---:|---:|---:|---:|
| A | 884.22 | 442.11 | 1326.33 | 1152.05 | 2514.07 | 0.500% |
| B | 325.59 | 162.80 | 488.39 | -327.38 | 130.16 | -0.162% |
| MANTENER | 213.90 | 107.00 | 320.90 | 193709.98 | 194322.03 | 1937.100% |

B: dinero invertido de media 2.63% de la cuenta; peor día -2.42%; peor caída desde máximo -11.85% (peor caso, con los mínimos del día).

Saltos de límites de cuenta en B: ninguno

Stops en B: 44
- 2020-09-05 BNB: stop, -99.98 USDT (-1.00% de la cuenta al entrar)
- 2021-02-26 ETH: stop, -107.74 USDT (-1.00% de la cuenta al entrar)
- 2021-02-28 BTC: stop, -107.74 USDT (-1.00% de la cuenta al entrar)
- 2021-02-28 ETH: stop, -106.09 USDT (-1.00% de la cuenta al entrar)
- 2021-03-25 BNB: stop, -104.53 USDT (-1.00% de la cuenta al entrar)
- 2021-04-22 BTC: stop, -105.06 USDT (-1.00% de la cuenta al entrar)
- 2021-05-16 BTC: stop, -105.20 USDT (-1.00% de la cuenta al entrar)
- 2021-05-19 ETH: stop, -104.15 USDT (-1.00% de la cuenta al entrar)
- 2021-05-19 BNB: stop, -104.15 USDT (-1.00% de la cuenta al entrar)
- 2021-05-20 ETH: stop, -102.07 USDT (-1.00% de la cuenta al entrar)
- 2021-06-20 SOL: stop, -107.44 USDT (-1.00% de la cuenta al entrar)
- 2021-06-21 ETH: stop, -107.44 USDT (-1.00% de la cuenta al entrar)
- 2021-06-22 BNB: stop, -105.29 USDT (-1.00% de la cuenta al entrar)
- 2021-09-14 SOL: stop, -106.15 USDT (-1.00% de la cuenta al entrar)
- 2021-09-21 ETH: stop, -105.09 USDT (-1.00% de la cuenta al entrar)
- 2021-11-16 ETH: stop, -106.41 USDT (-1.00% de la cuenta al entrar)
- 2021-11-18 SOL: stop, -105.34 USDT (-1.00% de la cuenta al entrar)
- 2021-11-18 BNB: stop, -105.34 USDT (-1.00% de la cuenta al entrar)
- 2021-12-04 BTC: stop, -103.86 USDT (-1.00% de la cuenta al entrar)
- 2021-12-04 BNB: stop, -103.86 USDT (-1.00% de la cuenta al entrar)
- 2021-12-10 SOL: stop, -102.31 USDT (-1.00% de la cuenta al entrar)
- 2021-12-13 SOL: stop, -101.19 USDT (-1.00% de la cuenta al entrar)
- 2022-01-07 ETH: stop, -102.04 USDT (-1.00% de la cuenta al entrar)
- 2022-01-07 SOL: stop, -102.04 USDT (-1.00% de la cuenta al entrar)
- 2022-01-08 BNB: stop, -102.04 USDT (-1.00% de la cuenta al entrar)
- 2022-01-21 BNB: stop, -98.98 USDT (-1.00% de la cuenta al entrar)
- 2023-03-09 BTC: stop, -100.06 USDT (-1.00% de la cuenta al entrar)
- 2023-03-10 ETH: stop, -99.69 USDT (-1.00% de la cuenta al entrar)
- 2023-06-05 BNB: stop, -99.44 USDT (-1.00% de la cuenta al entrar)
- 2023-08-17 BTC: stop, -100.80 USDT (-1.00% de la cuenta al entrar)
- 2023-08-17 ETH: stop, -100.80 USDT (-1.00% de la cuenta al entrar)
- 2023-08-22 SOL: stop, -98.79 USDT (-1.00% de la cuenta al entrar)
- 2024-03-19 ETH: stop, -101.61 USDT (-1.00% de la cuenta al entrar)
- 2024-04-13 ETH: stop, -104.30 USDT (-1.00% de la cuenta al entrar)
- 2024-04-13 SOL: stop, -104.30 USDT (-1.00% de la cuenta al entrar)
- 2024-04-30 SOL: stop, -102.11 USDT (-1.00% de la cuenta al entrar)
- 2024-06-14 SOL: stop, -104.21 USDT (-1.00% de la cuenta al entrar)
- 2024-06-24 BTC: stop, -102.89 USDT (-1.00% de la cuenta al entrar)
- 2024-07-05 ETH: stop, -102.33 USDT (-1.00% de la cuenta al entrar)
- 2024-07-05 BNB: stop, -101.60 USDT (-1.00% de la cuenta al entrar)
- 2024-08-02 SOL: stop, -100.44 USDT (-1.00% de la cuenta al entrar)
- 2024-08-04 BTC: stop, -100.44 USDT (-1.00% de la cuenta al entrar)
- 2024-08-04 BNB: stop, -98.94 USDT (-1.00% de la cuenta al entrar)
- 2024-09-06 BNB: stop, -97.44 USDT (-1.00% de la cuenta al entrar)

## Resultados: EXAMEN: 2024-11-24 a 2026-12-31 (768 días)

| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima | Operaciones | Aciertos | Cerradas por fin de tramo |
|---|---|---:|---:|---:|---:|---:|---:|
| A | CONJUNTO | 1925.95 | 19.26% | -8.33% | 62 | 42/62 (67.7%) | 0 |
| A | BTC | 278.25 | 11.13% | -11.78% | 17 | 12/17 (70.6%) | 0 |
| A | ETH | 653.33 | 26.13% | -11.55% | 14 | 10/14 (71.4%) | 0 |
| A | SOL | 77.47 | 3.10% | -18.53% | 17 | 9/17 (52.9%) | 0 |
| A | BNB | 916.90 | 36.68% | -8.09% | 14 | 11/14 (78.6%) | 0 |
| B | CONJUNTO | 279.12 | 2.79% | -3.60% | 65 | 44/65 (67.7%) | 0 |
| B | BTC | 69.90 | 0.70% | -1.57% | 17 | 12/17 (70.6%) | 0 |
| B | ETH | 141.33 | 1.41% | -1.66% | 16 | 11/16 (68.8%) | 0 |
| B | SOL | -68.64 | -0.69% | -2.29% | 18 | 10/18 (55.6%) | 0 |
| B | BNB | 136.53 | 1.37% | -1.51% | 14 | 11/14 (78.6%) | 0 |
| MANTENER | CONJUNTO | -5203.59 | -52.04% | -68.96% | 4 | 0/4 (0.0%) | 4 |
| MANTENER | BTC | -1239.79 | -49.59% | -65.44% | 1 | 0/1 (0.0%) | 1 |
| MANTENER | ETH | -1325.23 | -53.01% | -72.48% | 1 | 0/1 (0.0%) | 1 |
| MANTENER | SOL | -1915.15 | -76.61% | -79.31% | 1 | 0/1 (0.0%) | 1 |
| MANTENER | BNB | -723.41 | -28.94% | -67.48% | 1 | 0/1 (0.0%) | 1 |

| Versión | Comisiones pagadas | Deslizamiento | Total costes | Ganancia con costes | Ganancia si costaran cero | Media por operación, neta |
|---|---:|---:|---:|---:|---:|---:|
| A | 345.23 | 172.62 | 517.84 | 1925.95 | 2488.01 | 1.193% |
| B | 129.37 | 64.69 | 194.06 | 279.12 | 483.32 | 0.464% |
| MANTENER | 14.79 | 7.39 | 22.19 | -5203.59 | -5189.18 | -52.036% |

B: dinero invertido de media 2.37% de la cuenta; peor día -2.66%; peor caída desde máximo -4.31% (peor caso, con los mínimos del día).

Saltos de límites de cuenta en B: ninguno

Stops en B: 10
- 2024-12-20 ETH: stop, -102.54 USDT (-1.00% de la cuenta al entrar)
- 2025-01-13 ETH: stop, -101.86 USDT (-1.00% de la cuenta al entrar)
- 2025-02-03 SOL: stop, -102.39 USDT (-1.00% de la cuenta al entrar)
- 2025-02-03 BNB: stop, -102.39 USDT (-1.00% de la cuenta al entrar)
- 2025-02-26 BTC: stop, -100.99 USDT (-1.00% de la cuenta al entrar)
- 2025-08-01 SOL: stop, -100.76 USDT (-1.00% de la cuenta al entrar)
- 2025-09-25 SOL: stop, -101.73 USDT (-1.00% de la cuenta al entrar)
- 2025-11-03 SOL: stop, -104.73 USDT (-1.00% de la cuenta al entrar)
- 2025-11-04 ETH: stop, -103.92 USDT (-1.00% de la cuenta al entrar)
- 2025-11-04 BNB: stop, -103.92 USDT (-1.00% de la cuenta al entrar)

Cada tramo empieza con 10.000 USDT. En A y MANTENER el porcentaje por moneda es
sobre sus 2.500 USDT; en B, sobre la cuenta entera. La caída máxima de las
tablas se mide con cierres diarios.

## Lectura de las cifras
- **B, la que se juzga:** pierde 3,27% en el ajuste y gana 2,79% en el examen.
  El signo cambia de un tramo a otro.
- **Costes en B:** en el ajuste pagó 488,39 USDT; sin costes habría ganado
  130,16 en vez de perder 327,38. En el examen pagó 194,06; sin costes habría
  ganado 483,32 en vez de 279,12. La diferencia no coincide exactamente con lo
  pagado porque sin costes cambian los tamaños y el nivel del stop.
- **Stops en B:** en el ajuste, 44 stops restan 4.531,72 USDT y las otras 120
  salidas suman 4.204,34. En el examen, 10 stops restan 1.025,23 y las otras 55
  salidas suman 1.304,35.
- **Frente a comprar y aguantar:** A gana mucho menos en el ajuste (11,52%
  contra 1.937,10%) y queda por delante en el examen (19,26% contra -52,04%).
  El examen es un tramo bajista para las cuatro monedas. B tiene de media
  menos del 3% de la cuenta invertido, así que su ganancia y su caída no son
  comparables directamente con las de MANTENER.
- **Límites de cuenta:** el diario del 3% y el de caída del 15% no saltaron en
  ningún tramo. Los 54 stops están listados arriba con su fecha.

## Interpretaciones y dudas
- **Señal nueva tras un stop:** se exige que la condición de compra se encienda
  desde apagada, en el cierre del día del stop o después. Si se exige que antes
  haya un cierre con la condición apagada después del stop, B da -3,00% en el
  ajuste con 157 operaciones. No se midió en el examen.
- **Límite diario:** se cuenta desde el cierre UTC anterior e impide entradas
  nuevas; no cierra posiciones. No saltó, así que no afecta al resultado.
- **Límite de caída:** dejaría la cuenta cerrada hasta el final del tramo. No
  saltó.
- **MANTENER y SOL:** compra SOL el 2021-02-27, no cuando empezó a cotizar.
  Esos 2.500 USDT están en efectivo hasta entonces.
- **Stop:** se supone ejecutado a su precio menos el deslizamiento. En un
  desplome real puede salir peor.
- **Examen:** son 65 operaciones en B, y las cuatro monedas suelen caer a la
  vez; no son 65 pruebas independientes.

## Comprobaciones hechas en el ajuste, antes del examen
- Señales recalculadas aparte con pandas: idénticas en las cuatro monedas.
- Cortar los datos en distintas fechas no cambia las señales anteriores.
- Operaciones y ganancia de A por moneda: iguales con un cálculo independiente.
- En B, cada stop coincide con un mínimo que lo toca y pierde el 1% de la
  cuenta al entrar, costes incluidos.

## Repetir la prueba
```
python3 estrategias/003-rebote.py --datos datos --comision 0.001 --deslizamiento 0.0005 --tramo ambos --csv informes/003-operaciones.csv
```
Tarda menos de un segundo. Las operaciones de A, B y MANTENER están en
informes/003-operaciones.csv.

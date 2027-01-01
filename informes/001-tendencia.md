# Informe 001 - Tendencia

## Congelado antes del examen
Escrito con el ajuste ya visto y el examen sin ejecutar.
SHA-256 del código: 0c26e580e48836fcc07932ce7cc06147991534ff4326512d755a050762792b4e
- Medias de 50 y 200 días; stop del 20%; riesgo 1%; límite diario 3% y de caída 15% (leídos de limites.json).
- Combinaciones de parámetros probadas: 1. No se optimizó nada.
- Versión que se juzga: B. A y B-cierre son informativas.

## Resultado en breve
En el examen, la versión que se juzga (B) pierde un 7,04%. Comprar y aguantar
pierde un 52,04%, pero B solo tuvo invertido de media un 8,32% de la cuenta.
Con todo el dinero puesto, la misma señal (A) pierde un 53,09%, algo más que aguantar.
En el ajuste, B gana un 103,77% frente a un 1.937,10% de aguantar, con solo 3 operaciones.

## Regla probada
- Compra si la media simple de 50 cierres supera a la de 200; vende cuando cae por debajo.
- Señal con la vela cerrada; operación en la apertura del día siguiente (hora UTC).
- A: 25% del capital a cada moneda, todo dentro o todo fuera; cada parte reinvierte lo suyo.
- B: una sola cuenta. Stop (venta automática de protección) un 20% bajo la entrada.
  Tamaño para perder el 1% de la cuenta si salta, costes incluidos. Tras un stop,
  espera un cruce nuevo. Aplica los límites de la cuenta.
- MANTENER: mismo reparto inicial, mismas fechas y mismos costes, sin reequilibrar.
- Capital simulado: 10.000 USDT, que empiezan de cero en cada tramo.

## Datos
- Origen: archivos públicos de Binance (spot, velas de 1 día), en datos/*USDT_1d.csv.
- Del 2020-01-01 al 2026-12-31; SOL, desde el 2020-08-11. El código comprueba que no haya huecos ni repetidas.
- Corte común: 70% de los días del calendario. El examen empieza el 2024-11-24.
- Los primeros 200 días de cada moneda solo sirven para calcular la media. Se opera
  desde el 2020-07-19 (SOL, desde el 2021-02-27); MANTENER compra desde esas mismas fechas.
  Mientras tanto, la parte de SOL espera en efectivo.
- En el examen, las medias usan también cierres anteriores al corte, nunca posteriores.

## Costes, por lado
- Comisión 0,10%: SUPUESTO.
- Deslizamiento 0,05%: SUPUESTO. También se aplica a stops y cierres por límite;
  en caídas bruscas el real podría ser mayor.
## AJUSTE: 2020-07-19 a 2024-11-23 (1589 días)

| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima | Operaciones | Aciertos | Cerradas por fin de tramo |
|---|---|---:|---:|---:|---:|---:|---:|
| A | CONJUNTO | 162807.53 | 1628.08% | -59.86% | 20 | 13/20 (65.0%) | 3 |
| A | BTC | 20889.00 | 835.56% | -56.96% | 5 | 4/5 (80.0%) | 1 |
| A | ETH | 31278.52 | 1251.14% | -57.20% | 4 | 3/4 (75.0%) | 0 |
| A | SOL | 65246.34 | 2609.85% | -78.48% | 5 | 3/5 (60.0%) | 1 |
| A | BNB | 45393.68 | 1815.75% | -77.38% | 6 | 3/6 (50.0%) | 1 |
| B | CONJUNTO | 10377.09 | 103.77% | -15.07% | 3 | 3/3 (100.0%) | 0 |
| B | BTC | 2154.85 | 21.55% | -4.71% | 1 | 1/1 (100.0%) | 0 |
| B | ETH | 2885.15 | 28.85% | -5.29% | 1 | 1/1 (100.0%) | 0 |
| B | SOL | 0.00 | 0.00% | 0.00% | 0 | - | 0 |
| B | BNB | 5337.09 | 53.37% | -14.17% | 1 | 1/1 (100.0%) | 0 |
| MANTENER | CONJUNTO | 193709.98 | 1937.10% | -76.07% | 4 | 4/4 (100.0%) | 4 |
| MANTENER | BTC | 24047.61 | 961.90% | -76.63% | 1 | 1/1 (100.0%) | 1 |
| MANTENER | ETH | 33394.93 | 1335.80% | -79.30% | 1 | 1/1 (100.0%) | 1 |
| MANTENER | SOL | 44261.19 | 1770.45% | -96.27% | 1 | 1/1 (100.0%) | 1 |
| MANTENER | BNB | 92006.25 | 3680.25% | -70.86% | 1 | 1/1 (100.0%) | 1 |
| B-cierre | CONJUNTO | 10248.05 | 102.48% | -15.61% | 3 | 3/3 (100.0%) | 0 |

B: dinero invertido de media 3.67% de la cuenta; peor día -13.33%; peor caída desde máximo -15.07% (peor caso, con los mínimos del día).
Saltos de límites de cuenta en B: 

- 2020-09-03: pérdida diaria: sin entradas nuevas hasta mañana
- 2020-11-26: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-01-04: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-01-08: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-01-10: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-01-11: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-01-15: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-01-20: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-01-21: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-01-27: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-02-07: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-02-15: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-02-20: pérdida diaria: sin entradas nuevas hasta mañana
- 2021-02-22: caída máxima: todo cerrado hasta el fin del tramo
- 2021-02-22: pérdida diaria: sin entradas nuevas hasta mañana
Stops en B: ninguno

## EXAMEN: 2024-11-24 a 2026-12-31 (768 días)

| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima | Operaciones | Aciertos | Cerradas por fin de tramo |
|---|---|---:|---:|---:|---:|---:|---:|
| A | CONJUNTO | -5309.33 | -53.09% | -58.91% | 12 | 2/12 (16.7%) | 0 |
| A | BTC | -1517.20 | -60.69% | -63.77% | 3 | 0/3 (0.0%) | 0 |
| A | ETH | -1283.06 | -51.32% | -59.40% | 3 | 1/3 (33.3%) | 0 |
| A | SOL | -1844.98 | -73.80% | -75.04% | 3 | 0/3 (0.0%) | 0 |
| A | BNB | -664.08 | -26.56% | -61.47% | 3 | 1/3 (33.3%) | 0 |
| B | CONJUNTO | -703.60 | -7.04% | -13.40% | 12 | 2/12 (16.7%) | 0 |
| B | BTC | -272.55 | -2.73% | -3.13% | 3 | 0/3 (0.0%) | 0 |
| B | ETH | -83.20 | -0.83% | -4.43% | 3 | 1/3 (33.3%) | 0 |
| B | SOL | -295.90 | -2.96% | -4.38% | 3 | 0/3 (0.0%) | 0 |
| B | BNB | -51.94 | -0.52% | -4.13% | 3 | 1/3 (33.3%) | 0 |
| MANTENER | CONJUNTO | -5203.59 | -52.04% | -68.96% | 4 | 0/4 (0.0%) | 4 |
| MANTENER | BTC | -1239.79 | -49.59% | -65.44% | 1 | 0/1 (0.0%) | 1 |
| MANTENER | ETH | -1325.23 | -53.01% | -72.48% | 1 | 0/1 (0.0%) | 1 |
| MANTENER | SOL | -1915.15 | -76.61% | -79.31% | 1 | 0/1 (0.0%) | 1 |
| MANTENER | BNB | -723.41 | -28.94% | -67.48% | 1 | 0/1 (0.0%) | 1 |
| B-cierre | CONJUNTO | -703.60 | -7.04% | -13.40% | 12 | 2/12 (16.7%) | 0 |

B: dinero invertido de media 8.32% de la cuenta; peor día -6.68%; peor caída desde máximo -13.40% (peor caso, con los mínimos del día).
Saltos de límites de cuenta en B: 

- 2025-10-10: pérdida diaria: sin entradas nuevas hasta mañana

Stops en B: 

- 2024-12-09 SOL: stop, -100.00 USDT (-1.00% de la cuenta al entrar)
- 2025-01-13 ETH: stop, -100.08 USDT (-1.00% de la cuenta al entrar)
- 2025-02-03 BNB: stop, -100.00 USDT (-1.00% de la cuenta al entrar)
- 2025-03-10 BTC: stop, -100.00 USDT (-1.00% de la cuenta al entrar)
- 2025-11-17 SOL: stop, -99.21 USDT (-1.00% de la cuenta al entrar)
- 2026-11-13 ETH: stop, -96.84 USDT (-1.00% de la cuenta al entrar)
- 2026-11-13 SOL: stop, -96.69 USDT (-1.00% de la cuenta al entrar)
- 2026-11-14 BNB: stop, -97.07 USDT (-1.00% de la cuenta al entrar)
- 2026-11-15 BTC: stop, -97.17 USDT (-1.00% de la cuenta al entrar)

## Cómo leer las tablas
- Por moneda, A y MANTENER van en % de su parte (2.500 USDT); B va en % de la cuenta
  entera (10.000 USDT), porque comparte una sola cuenta.
- La caída máxima se mide con cierres diarios. Una operación abierta al final del
  tramo se liquida al último cierre, con costes, y cuenta como operación.
- "Aciertos" son las operaciones con ganancia neta positiva.

## Interpretaciones que la idea no fijaba
1. Límite de caída (15%): se vigila durante el día suponiendo que los mínimos de las
   cuatro monedas coinciden, y se vende al tocarlo. Después B queda parada hasta el
   fin del tramo, porque CLAUDE.md no dice cuándo se reanuda. En el ajuste saltó el
   2021-02-22 y B no volvió a operar: sus cifras de ajuste cubren solo unos 7 meses de mercado.
   B-cierre mira el límite solo al cierre y vende en la apertura siguiente.
2. Límite diario (3%): bloquea compras nuevas hasta el día siguiente, pero no vende lo
   abierto. Como solo se compra en la apertura, en la práctica no cambió ninguna
   operación salvo que el salto ocurra en la propia apertura.
3. Una posición que crece mucho no se recorta. Por eso la cuenta pudo perder más de un 3%
   en un día y llegar al 15% de caída aunque cada entrada arriesgara el 1%.

## Cambio hecho antes del examen
La primera versión del código detectaba la caída del 15% con los mínimos del día pero vendía
en la apertura siguiente, a mejor precio del razonable. Daba un 118,45% a B en el ajuste.
Se corrigió a vender al tocar el límite (103,77%). El examen no se había ejecutado.

## Comprobaciones, solo con el tramo de ajuste y casos inventados para probar el código
- Borrar las velas posteriores no cambia señales ni resultados; cortar en 15 fechas al azar tampoco cambia las entradas ya hechas.
- Otro cálculo independiente de A con pandas da los mismos porcentajes en las cuatro monedas.
- El riesgo al entrar de las tres operaciones de B es del 1,00%. Stop, hueco bajo el
  stop y espera de cruce se comprobaron con velas inventadas que no entran en ninguna cifra.

## Límites de esta prueba
- Muestra pequeña: 12 operaciones de B en el examen y 3 en el ajuste.
- Las cuatro monedas se eligieron hoy y siguen existiendo, lo que favorece el pasado.
- Con velas diarias no se conoce el orden de los precios dentro del día.

## Repetir la prueba
```
cd /home/user/Analisis_Tiendas
python3 estrategias/001-tendencia.py --datos datos --comision 0.001 --deslizamiento 0.0005 --tramo ambos --csv informes/001-operaciones.csv
```
El examen se ejecutó una sola vez el 2027-01-01. La lista de operaciones está en
informes/001-operaciones.csv; incluye A, B, MANTENER y B-cierre (columna "version").

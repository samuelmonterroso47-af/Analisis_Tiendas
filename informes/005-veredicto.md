# Veredicto 005 - Cambio de mes (abogado)
Se juzga la versión B (con límites), examen 2024-11-24 a 2026-12-31.
Capital 10.000 USDT; 0,10% de comisión y 0,05% de deslizamiento por lado.

| Comprobación | Cifra | ¿Pasa? |
|---|---|---|
| 1. Reproducir el informe | CSV y tablas idénticos | Sí |
| 2. Mirar al futuro | 0 cambios en 7 cortes | Sí |
| 3. Quitar los 3 mejores meses | De -189,71 a -403,85 USDT | No |
| 4. Doble de comisiones | -233,08 USDT (sin costes: -123,09) | No |
| 5. 1.000 versiones al azar | Gana a 448; mínimo 950 | No |
| 6. Otros fallos | Ver abajo | No |

## Detalle
- Resultado confirmado: +778,17 USDT (+7,78%) en el ajuste y -189,71
  (-1,90%) en el examen. No se contrastaron los precios con otra fuente.
- Futuro: la entrada depende solo de la fecha. Si los datos se cortan
  dentro de una ventana, el código la omite; no mira precios.
- Sin las tres mejores compras: -288,55 USDT. Con comisión y
  deslizamiento dobles: -260,93.
- Azar (semilla 5), moviendo la cesta entera con los mismos stops,
  tamaños y costes:

| Tramo | Versión | Gana a | Real | Mediana del azar | Umbral 95% |
|---|---|---:|---:|---:|---:|
| Examen | B | 448 | -189,71 | -156,32 | +249,03 |
| Examen | A | 430 | -1.918,62 | -1.502,94 | +2.995,13 |
| Ajuste | B | 804 | +778,17 | +362,34 | +1.226,94 |
| 2020-2026 | B | 750 | +573,70 | +176,70 | +1.154,85 |

- Un solo año bueno. B en cuenta continua, por año de entrada (USDT):
  2020 +199,90; 2021 +1.019,20; 2022 +37,61; 2023 +11,93; 2024 -418,89;
  2025 -85,29; 2026 -190,76. Sin 2021, el total sería -445,50.
- Solo 25 meses independientes, aunque sean 100 compras.
- Parámetros pocos y fijados de antemano: sin señales de sobreajuste.
- Límites respetados en B: peor cesta -1,000%, peor día -1,18%, peor
  caída del examen -2,79%. El stop se supone ejecutado a su precio; un
  desplome podría superar el 1%.
- Versión A no operable: cayó un 32,51% en el examen y perdió un 14,37%
  en una sola cesta.
- Aguantar perdió un 52,04%. B perdió menos con solo un 1,13% invertido
  de media; eso no demuestra ventaja.

## Fallo más grave
La señal no muestra ventaja: pierde incluso sin costes y queda por debajo
de la mediana del azar. El beneficio anterior depende de 2021.

SUSPENDIDA

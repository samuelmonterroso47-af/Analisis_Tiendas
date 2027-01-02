# 005 - Cambio de mes
Mercado y vela: BTC, ETH, SOL y BNB contra USDT, velas de 1 día (datos/*_1d.csv).
Regla: Compra las cuatro a la vez en la apertura del último día natural de
cada mes (UTC), con un stop un 10% bajo la entrada. Vende todo lo que quede
en la apertura del día 4 del mes siguiente.
Quién pierde al otro lado y por qué: (hipótesis) quien vende a fin de mes
porque necesita efectivo para pagos, sin elegir el precio, y quien compra
en automático los primeros días del mes al cobrar o recibir aportaciones,
aunque pague algo más. Ninguno opera por el precio, sino por el calendario.
En qué tipo de mercado deja de funcionar: en desplomes, porque la regla
compra sin mirar la tendencia; cuando no entra dinero nuevo; y si muchos ya
se adelantan a esas fechas, porque la ventaja desaparece.
Fuentes: leídas solo en resúmenes de búsqueda, no en el texto completo.
Nada de esto está comprobado por nosotros.
- Kumar (2022), Managerial Finance: rendimientos mayores en el cambio de
  mes en BTC, ETH y LTC, de agosto de 2015 a agosto de 2021.
  https://emerald.com/insight/content/doi/10.1108/MF-02-2022-0084/full/html
- Vasileiou (2023), IJBAF: encuentra el efecto en BTC y ETH, pero no
  siempre supera a comprar y aguantar.
  https://ideas.repec.org/a/ids/injbaf/v13y2023i3p388-402.html
- Etula y otros (2020), Review of Financial Studies: explica el efecto por
  las necesidades de efectivo a fin de mes. Estudia mercados tradicionales;
  aplicarlo a criptomonedas es hipótesis nuestra.
  https://academic.oup.com/rfs/article/33/1/75/5494694

## Por qué no es una variante de las suspendidas
No usa medias, máximos, RSI ni subidas pasadas: el precio no interviene en
la entrada. Solo interviene el calendario, que se conoce de antemano.

## Fijado antes de ver resultados
- No se optimiza nada. Solo compras, sin deuda. Valores únicos:
  - Entrada el último día del mes y salida tras los tres primeros del
    siguiente: es la ventana de Vasileiou (2023), en días naturales porque
    este mercado no cierra. Son cuatro velas completas.
  - Cuatro monedas a partes iguales: evita elegir la que mejor salga.
  - Stop del 10%: el mismo que en 003, también de pocos días.
  - Riesgo conjunto del 1%, un 0,25% por moneda: caen juntas y cuentan casi
    como una operación. Es más estricto que limites.json, no lo cambia.
- Señal con la vela del penúltimo día del mes ya cerrada; operación en la
  apertura siguiente. Solo usa la fecha, ningún dato posterior.
- Cada tramo empieza en USDT. Solo se abre una ventana si caben dentro del
  tramo la entrada y la apertura del día 4; si no, se omite.
- Una moneda sin vela el día de entrada no participa y su parte se queda en
  USDT, sin repartirla entre las demás.
- Dos versiones, con la misma señal:
  A) Señal pura: 25% del capital de ese momento a cada moneda, costes
     incluidos, sin stop ni límites de cuenta. Solo sirve para comparar
     con comprar y aguantar.
  B) Con límites: la que se podría operar y la que se juzga. Stop un 10%
     bajo la entrada de cada moneda, comprobado con el mínimo de las cuatro
     velas, incluida la de entrada; si una apertura posterior ya está por
     debajo, sale a la apertura. Tamaño por moneda para que tocar el stop,
     costes incluidos, pierda el 0,25% de la cuenta. Un hueco de precio
     puede hacer perder más. Tras un stop, esa moneda espera al mes
     siguiente. Aplica además los límites diario y de caída de
     limites.json; si impiden entrar ese día, se pierde la ventana.
- Comparación: comprar y aguantar las mismas monedas, mismo reparto
  inicial, mismas fechas y mismos costes, sin reequilibrar.
- Comparación con el azar: mover la cesta entera, las cuatro monedas
  juntas, a ventanas de cuatro velas en fechas al azar que no se solapen,
  tantas como meses operados, con los mismos stops, tamaños y costes.
- Unidad de recuento: el mes. Las compras de las cuatro monedas son una
  sola operación, también al quitar las tres mejores.
- Costes por lado: comisión 0,10% y deslizamiento 0,05% (SUPUESTOS).

## Debilidades conocidas antes de probar
- Pocas pruebas: da 24 cambios de mes en dos años, no los 30 deseados. Son
  hasta 96 compras, pero no cuentan como 96 pruebas independientes.
- Con tan pocos meses, una ventaja pequeña puede no distinguirse del azar.
  Si no llega al umbral, se suspende; no se cambian los días para repetir.
- Los estudios de BTC y ETH coinciden en parte con el tramo de ajuste. Un
  buen ajuste no sería confirmación; cuenta el examen.
- No hemos encontrado una prueba rigurosa de que el efecto siga vivo
  después de 2021.

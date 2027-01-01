# 004 - Rotación
Mercado y vela: BTC, ETH, SOL y BNB contra USDT, velas de 1 día (datos/*_1d.csv).
Regla: Cada lunes ordena las cuatro por su subida en 90 días y compra la
primera si está en positivo. Si ninguna está en positivo, vende y se
queda en USDT.
Quién pierde al otro lado y por qué: (hipótesis) quien vende pronto a la
más fuerte y quien se queda en las rezagadas esperando que la alcancen.
En qué tipo de mercado deja de funcionar: cuando el liderazgo cambia
cada pocas semanas y cuando la más fuerte se desploma de golpe.
Fuentes: regla propuesta por el dueño.

## Fijado antes de ver resultados
- 90 días, lunes y una sola moneda: no se optimiza nada. Solo compras,
  sin deuda.
- Se ordena con el cierre del domingo (UTC) frente al de 90 días antes y
  se opera en la apertura del lunes. Una moneda sin 90 días de historia
  no participa. Cada tramo empieza en USDT y espera al primer lunes.
- Si la primera sigue siendo la misma, se mantiene sin tocar el tamaño.
  Si cambia, se vende y se compra, pagando costes en las dos.
- Dos versiones, con la misma señal:
  A) Señal pura: 100% del capital en la elegida. Solo sirve para
     comparar con comprar y aguantar.
  B) Con límites: la que se podría operar y la que se juzga. Stop de
     protección a un 20% bajo la entrada, comprobado con el mínimo del
     día; si la apertura ya está por debajo, sale a la apertura. Tamaño
     para que tocar el stop, costes incluidos, pierda como máximo el 1%
     de la cuenta. Tras un stop, espera en USDT al lunes siguiente.
     Aplica además los límites diario y de caída de limites.json.
- Comparación: comprar y aguantar las cuatro monedas al 25% inicial,
  mismas fechas y mismos costes, sin reequilibrar. Además, solo BTC.
- Costes por lado: comisión 0,10% (tarifa estándar de Binance al
  contado, sin descuentos; SUPUESTO hasta confirmar la cuenta) y
  deslizamiento 0,05% (SUPUESTO).

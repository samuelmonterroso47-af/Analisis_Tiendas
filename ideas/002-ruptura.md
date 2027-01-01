# 002 - Ruptura
Mercado y vela: BTC, ETH, SOL y BNB contra USDT, velas de 1 día (datos/*_1d.csv).
Regla: Compra cuando el cierre supera el máximo de los 55 días
anteriores. Vende todo cuando el cierre pierde el mínimo de los 20 días
anteriores.
Quién pierde al otro lado y por qué: (hipótesis) quien vende en máximos
pensando que ya subió demasiado y quien apuesta a la baja y debe recomprar.
En qué tipo de mercado deja de funcionar: mercados laterales, donde las
rupturas fallan y el precio vuelve al rango.
Fuentes: regla propuesta por el dueño.

## Fijado antes de ver resultados
- 55 y 20 fijos: no se optimiza nada. Solo compras, sin deuda.
- Se usan máximos y mínimos de las velas, sin contar el día actual.
- Señal con vela cerrada; operación en la apertura del día siguiente.
  Los indicadores pueden usar velas anteriores al tramo, nunca
  posteriores. Cada tramo empieza sin posición y espera una entrada.
- Dos versiones, con la misma señal:
  A) Señal pura: 25% del capital inicial a cada moneda, todo dentro o
     todo fuera. Solo sirve para comparar con comprar y aguantar.
  B) Con límites: la que se podría operar y la que se juzga. Stop de
     protección a un 20% bajo la entrada, comprobado con el mínimo del
     día; si la apertura ya está por debajo, sale a la apertura. Tamaño
     para que tocar el stop, costes incluidos, pierda como máximo el 1%
     de la cuenta. Tras un stop, solo se reentra con una señal nueva.
     Aplica además los límites diario y de caída de limites.json.
- Comparación: comprar y aguantar las mismas monedas, mismo reparto
  inicial, mismas fechas y mismos costes, sin reequilibrar.
- Costes por lado: comisión 0,10% (tarifa estándar de Binance al
  contado, sin descuentos; SUPUESTO hasta confirmar la cuenta) y
  deslizamiento 0,05% (SUPUESTO).

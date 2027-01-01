# 003 - Rebote
Mercado y vela: BTC, ETH, SOL y BNB contra USDT, velas de 1 día (datos/*_1d.csv).
Regla: Solo si el cierre está por encima de su media de 200 días, compra
cuando el RSI de 2 días baja de 10. Vende todo cuando el cierre recupera
(supera) la media de 5 días.
Quién pierde al otro lado y por qué: (hipótesis) quien vende con prisa
en una caída corta, por miedo o por liquidación forzada.
En qué tipo de mercado deja de funcionar: cuando la caída corta es el
inicio de un desplome, y cuando los costes se comen ganancias pequeñas.
Fuentes: regla propuesta por el dueño.

## Fijado antes de ver resultados
- 200, 2, 10 y 5 fijos: no se optimiza nada. Solo compras, sin deuda.
- RSI con suavizado de Wilder; medias simples del cierre. El filtro de
  200 días se exige para entrar, no obliga a salir.
- Señal con vela cerrada; operación en la apertura del día siguiente.
  Los indicadores pueden usar velas anteriores al tramo, nunca
  posteriores. Cada tramo empieza sin posición y espera una entrada.
- Dos versiones, con la misma señal:
  A) Señal pura: 25% del capital inicial a cada moneda, todo dentro o
     todo fuera. Solo sirve para comparar con comprar y aguantar.
  B) Con límites: la que se podría operar y la que se juzga. Stop de
     protección a un 10% bajo la entrada, comprobado con el mínimo del
     día; si la apertura ya está por debajo, sale a la apertura. Tamaño
     para que tocar el stop, costes incluidos, pierda como máximo el 1%
     de la cuenta. Tras un stop, solo se reentra con una señal nueva.
     Aplica además los límites diario y de caída de limites.json.
- Comparación: comprar y aguantar las mismas monedas, mismo reparto
  inicial, mismas fechas y mismos costes, sin reequilibrar.
- Costes por lado: comisión 0,10% (tarifa estándar de Binance al
  contado, sin descuentos; SUPUESTO hasta confirmar la cuenta) y
  deslizamiento 0,05% (SUPUESTO).

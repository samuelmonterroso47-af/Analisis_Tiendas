# 001 - Tendencia
Mercado y vela: BTC, ETH, SOL y BNB contra USDT, velas de 1 día (datos/*_1d.csv).
Regla: Compra cuando la media simple de 50 días del cierre supera a la
de 200. Vende todo cuando la media de 50 cae por debajo de la de 200.
Quién pierde al otro lado y por qué: (hipótesis) quien vende pronto una
subida larga y quien compra caídas que siguen cayendo.
En qué tipo de mercado deja de funcionar: mercados laterales, con cruces
falsos repetidos, y giros bruscos, porque las medias reaccionan tarde.
Fuentes: regla propuesta por el dueño.

## Fijado antes de ver resultados
- Medias 50 y 200 fijas: no se optimiza nada. Solo compras, sin deuda.
- Señal con vela cerrada; operación en la apertura del día siguiente.
- Si al empezar un tramo la media de 50 ya está por encima, se entra en
  la primera apertura posible. Las medias pueden usar velas anteriores
  al tramo, nunca posteriores.
- Dos versiones, con la misma señal:
  A) Señal pura: 25% del capital inicial a cada moneda, todo dentro o
     todo fuera. Solo sirve para comparar con comprar y aguantar.
  B) Con límites: la que se podría operar y la que se juzga. Stop de
     protección a un 20% bajo la entrada, comprobado con el mínimo del
     día; si la apertura ya está por debajo, sale a la apertura. Tamaño
     para que tocar el stop, costes incluidos, pierda como máximo el 1%
     de la cuenta. Tras un stop no se reentra hasta un cruce nuevo.
     Aplica además los límites diario y de caída de limites.json.
- Comparación: comprar y aguantar las mismas monedas, mismo reparto
  inicial, mismas fechas y mismos costes, sin reequilibrar.
- Costes por lado: comisión 0,10% y deslizamiento 0,05% (SUPUESTOS).

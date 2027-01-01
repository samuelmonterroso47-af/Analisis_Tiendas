# AI Trading Desk (solo dinero ficticio)
Reglas y flujo: `CLAUDE.md`. Resultado del día: `reports/brief.md`.

Preparar: `pip install -r requirements-desk.txt` y `python3 data/download.py`
Pruebas: `python3 -m pytest -q tests_desk`
Motor, en un equipo siempre encendido: `python3 engine/paper_engine.py`
Parar entradas: crear un archivo `STOP.flag` en esta carpeta. Las salidas siguen funcionando.
Aprobar una ganadora: cambiar tú `approved` a `yes` en `reports/winners.csv`.

## Límites conocidos
- Histórico de futuros; precios en vivo de contado. El funding en vivo falta.
- Comisión 0,05% y deslizamiento 0,02% por lado son supuestos.
- Solo cuatro monedas que hoy siguen vivas: sesgo de supervivencia.
- La caída máxima del backtest se mide con operaciones cerradas.
- El motor exige 24 horas de historial de spread antes de la primera entrada.
- Los bloqueos frenan descuidos y atajos; no son una caja fuerte.

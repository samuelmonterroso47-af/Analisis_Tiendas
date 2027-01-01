# AI Trading Desk
Paper-trading bot built on market behaviors that repeat. Follows the 8-page guide "AI Trading Desk".
The owner does not code: speak to them in plain Spanish. Independent of any other trading project:
never read, import or copy another branch's strategies, data, ideas or results.

## Owner's answers
- Exchange: Binance (public data only, no account, no keys)
- Coins: BTC, ETH, SOL, BNB against USDT
- Pretend balance: 10,000 USDT
- Time zone: America/Guatemala. All files use UTC.

## Rules
1. Paper only. Real orders stay switched off; no code here can send one.
2. No reason it repeats, no test. Every idea needs a card: behavior, why it repeats, exact trigger,
   direction, time window, what would disprove it, source, UTC time.
3. Check ideas/graveyard.md first. Same behavior + trigger = repeat, even under a new name.
4. Under 9 of 12, it dies. The lower of Lead and Red team scores wins.
5. Hidden data (data/holdout, last 25%) is read once per idea, only by `backtest/backtest.py --final`.
6. Every test, failed ones too, is logged by the program in reports/trials.csv.
7. Locked strategy rules are never edited to rescue an idea.
8. Claude cannot change risk/ or remove STOP.flag. If STOP.flag exists, no new work and no entries.
9. Winners wait for the owner's approval in reports/winners.csv. Claude never approves one.
10. Missing data is marked missing, never guessed. Every number needs a source.

## Setup in a fresh container
`pip install -r requirements-desk.txt`, then `python3 data/download.py` if data/research is missing.

## Pipeline
ideas/inbox.md -> score (Lead + redteam) -> backtest/napkin.py -> ideas/survivors.md ->
strategies/<id>.py (locked) -> backtest/lab.py (fake twins) -> backtest/backtest.py ->
reports/winners.csv -> owner approves -> engine/paper_engine.py (through risk/risk_wall.py)

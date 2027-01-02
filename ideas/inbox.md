# Inbox
New predictions waiting for a score.

## funding-reset-short - Crowded longs under water
- Behavior: when longs are still paying high funding but price has already dropped over the past day, the crowd is losing twice. Price tends to slide further until the crowd closes and funding resets to normal.
- Why it repeats / who is forced: high funding means perpetual buyers outnumber sellers and pay to stay in, often with borrowed money. After a drop they have less margin and still owe the fee every 8 hours. They must add cash, close, or be liquidated, and each of those closes is a market sell.
- Exact trigger: let T be a funding payment time (00:00, 08:00 or 16:00 UTC). RAW(T) is true when the rate paid at T is >= 0.03% AND close of the 1h candle opening at T divided by the close of the candle opening at T-24h, minus 1, is <= -2.0%. The event happens when RAW(T) is true and RAW was false at all 9 previous payments (72 hours). Known at T+1h, when the candle opening at T closes. If any needed candle or rate is missing, no event.
- Direction: short. Entry at the open of the candle that opens at T+1h.
- Stop: 4% above entry.
- Timed exit: 24 hours after entry, at the open of the candle at entry + 24h.
- Settings (3, fixed now): funding threshold 0.03% (three times the usual 0.01% base rate); 24h drop 2.0%; quiet period 72h. Stop and exit are also fixed and are not to be tuned.
- Expected move vs cost: guess of about 1.0-1.5% average in our favor before costs, against about 0.2% normal round-trip cost and more under triple slippage. Funding is normally received by a short here, but do not count on it.
- Expected frequency: rough guess 150-300 events across the 4 coins, bunched in hot markets such as 2021 and early 2024. Not checked on data. Coins often trigger together, so independent events are fewer.
- What would disprove it: average net result <= 0 after costs; or no better than the same coin 24h earlier/later; or profit coming only from one year or one coin; or fewer than about 150 events. Main rival explanation: dips in bull markets with high funding get bought, which would make this lose.
- Data needed: 1h candles and 8h funding rates paid.
- Source: general reasoning, unverified
- Written at: 2027-01-01 07:46 UTC

## weekend-move-fade - Undo the big weekend move
- Behavior: a large price move made between Friday night and Sunday night is partly undone once the working week starts.
- Why it repeats / who is forced: on weekends many professional desks and bank transfers are off, so order books are thinner and a modest amount of forced or impatient trading moves price too far. When desks return, they trade against the excess and market makers unload the inventory they were forced to absorb. The habit comes from the weekly work calendar.
- Exact trigger: only the 1h candle opening Sunday 21:00 UTC (closing 22:00) can trigger. Let M = its close divided by the close of the candle opening Friday 21:00 UTC (48 hours earlier), minus 1. Event when M >= +4.0% or M <= -4.0%. Fixed UTC hours all year, no daylight-saving adjustment. If either candle is missing, no event.
- Direction: against the move. Short if M >= +4.0%, long if M <= -4.0%. Entry at the open of the Sunday 22:00 UTC candle.
- Stop: 4% against the position from entry.
- Timed exit: 24 hours after entry (Monday 22:00 UTC open).
- Settings (1, fixed now): weekend move size 4.0%. Stop and exit are also fixed and are not to be tuned.
- Expected move vs cost: guess that about a quarter to a third of the move is undone, so about 1.0-1.5% before costs, against about 0.2% normal round-trip cost and more under triple slippage.
- Expected frequency: at most one per coin per week, so a 24h shift can never be an event. Rough guess 250-400 events across the 4 coins. Not checked on data. Coins often move together on the same weekend.
- What would disprove it: average net result <= 0 after costs; or the same 48h-move rule measured 24h earlier/later works just as well (then it is ordinary bounce-back, not a weekend effect); or only the long side or only one year pays.
- Known weakness: CME crypto futures moved to 24/7 trading on 29 May 2026, so weekends may be less thin since then and the effect may fade. The cause was never tied to CME alone, and the CME link is weakest for BNB.
- Data needed: 1h candles only.
- Source: CME change: https://www.cmegroup.com/media-room/press-releases/2026/6/01/cme-group-announceslaunchof247cryptocurrencyfuturesandoptionstra (seen in search summary only). The fade itself: general reasoning, unverified
- Written at: 2027-01-01 07:46 UTC

## panic-hour-long - Buy after a forced-selling hour
- Behavior: one violent hour of selling on huge volume pushes price below where willing sellers would trade, and part of the fall is recovered over the next day.
- Why it repeats / who is forced: leveraged longs that run out of margin are closed by the exchange at market, whatever the price. Stops add to it. Those sellers do not choose the price, and they stop once their positions are gone. Buyers who step in demand a discount, which is the expected profit.
- Stand-in warning: we have no liquidation feed. A sharp drop plus extreme volume is only a STAND-IN for forced selling. It can also be real bad news with voluntary sellers, and we cannot tell them apart.
- Exact trigger: for each 1h candle t, RAW(t) is true when close/open - 1 <= -3.0% AND its quote volume >= 5.0 times the median quote volume of the 168 candles before it (t not included). The event happens when RAW(t) is true and RAW was false for all 48 previous candles. Known at the close of candle t. If any needed candle is missing, no event.
- Direction: long. Entry at the open of candle t+1.
- Stop: 5% below entry.
- Timed exit: 24 hours after entry.
- Settings (3, fixed now): hourly drop 3.0%; volume multiple 5.0; quiet period 48h. Stop and exit are also fixed and are not to be tuned.
- Expected move vs cost: guess of 1.5-2% average rebound before costs (about a third of a typical 4-6% panic drop), against about 0.2% normal round-trip cost. Slippage is worst exactly in these hours, so the triple-slippage test matters most here.
- Expected frequency: rough guess 200-400 events across the 4 coins, more in SOL, fewer in BTC. Not checked on data. Crashes hit all coins in the same hour, so independent events are far fewer.
- What would disprove it: average net result <= 0 after costs; or no better than the same coin 24h earlier/later; or equally large drops on ordinary volume rebound just as much (then volume says nothing about forced selling); or a few crash days make all the profit.
- Data needed: 1h candles with quote volume.
- Source: general reasoning, unverified
- Written at: 2027-01-01 07:46 UTC

## round-number-sweep-fade - Stop run through a round number that fails
- Behavior: price pokes through a fresh round number, sets off the stops waiting behind it, and closes the hour back on the original side. It then tends to move away from the number.
- Why it repeats / who is forced: people place stops just beyond round prices. When price touches them they become market orders and must fill. If price still cannot stay beyond the number after that forced flow, the forced traders are used up, and breakout traders who just entered are trapped and have to exit too. Chosen over session opens because it names who is forced; an opening hour only names a time.
- Exact trigger: for candle t, let P = close of candle t-1. Round step S: let K be the largest power of ten that is <= P (1, 10, 100, 1000, 10000...). S = 0.1*K if P/K < 5, otherwise S = 0.5*K. (Examples: P=3,200 gives S=100; P=64,000 gives S=5,000; P=150 gives S=10.) D = largest multiple of S strictly below P. U = smallest multiple of S strictly above P.
  - Long event: low(t) <= D*(1-0.005) AND close(t) > D AND the lows of all 48 candles before t are > D.
  - Short event: high(t) >= U*(1+0.005) AND close(t) < U AND the highs of all 48 candles before t are < U.
  - If both are true on the same candle, no event. Use decimal or integer math for multiples so rounding errors do not move a level. Known at the close of candle t. If any needed candle is missing, no event.
- Direction: long on a failed break down, short on a failed break up. Entry at the open of candle t+1.
- Stop: 3% against the position from entry.
- Timed exit: 24 hours after entry.
- Settings (2, fixed now): poke depth 0.5%; untouched period 48h. The step rule is part of the definition of a round number. Stop and exit are also fixed and are not to be tuned.
- Expected move vs cost: guess of about 0.8-1.2% before costs, against about 0.2% normal round-trip cost. This is the thinnest margin of the 4 cards.
- Expected frequency: rough guess 150-250 events across the 4 coins; could fall short of 150. Not checked on data. The same level cannot trigger again within 48h; a different level occasionally could.
- What would disprove it: average net result <= 0 after costs; or the same rule on non-round levels (D and U shifted by half a step) works as well, meaning the round number is irrelevant; or no better than the same coin 24h earlier/later; or fewer than about 150 events.
- Data needed: 1h candles only.
- Source: https://www.newyorkfed.org/research/staff_reports/sr150 (read as a search summary, not the full paper). It supports that stop orders bunch just beyond round numbers in currency markets in the 1990s. It also found that moves tend to CONTINUE for hours after stops are hit, which argues against a blind fade; that is why this card requires the close back inside. The fade after a failed break, and its use in crypto: general reasoning, unverified
- Written at: 2027-01-01 07:46 UTC

## trapped-shorts-long - Late shorts under water in a falling market
- Behavior: after about two weeks of falling prices, the first hourly close above every price of the last 3 days puts all recent short sellers at a loss at once. Their buying to get out pushes price further up over the next day.
- Why it repeats / who is forced: a falling market attracts late short sellers, often with borrowed money. A close above the highest price of the last 72 hours means anyone who opened a short in those 72 hours and still holds it is losing, before fees and funding, whatever price they got. Their stops usually sit just above recent highs, and the exchange closes the most leveraged ones at market. Closing a short is a market buy, so each forced exit pushes toward the next one.
- Stand-in warning: we have no liquidation or open-interest feed. Price proves recent shorts are losing, not how many there are or that they are being closed. Shorts opened earlier in the fall may still be in profit and are not forced.
- Exact trigger: for each 1h candle t, RAW(t) is true when close(t) > the highest high of the 72 candles before t (t not included) AND close(t) / close(t-336) - 1 <= -8.0%. The event happens when RAW(t) is true and RAW was false for all 72 previous candles. Known at the close of candle t. If any candle needed for RAW(t) or for those 72 earlier RAW values is missing, no event.
- Direction: long only. Entry at the open of candle t+1. There is no mirrored short version.
- Stop: 4% below entry.
- Timed exit: 24 hours after entry, at the open of the candle at entry + 24h.
- Settings (3, fixed now): recent window 72h (used for both the high and the quiet period); downtrend length 336h (14 days); downtrend size 8.0%. Stop and exit are also fixed and are not to be tuned.
- Why these numbers: 72h is long enough to hold several days of new shorts; 14 days at -8% is a fall plain enough to attract them on all four coins. Chosen by reasoning, not by looking at results.
- Expected move vs cost: guess of about 0.8-1.2% average before costs, against about 0.2% normal round-trip cost and more under triple slippage. Medium margin, not a wide one: part of the squeeze is already over when the candle closes.
- Expected frequency: rough guess 100-200 events across the 4 coins in the research period; could fall short of 150. Not checked on data. It needs a two-week fall, which bull years also have, but bear years should give more. Coins often trigger together, so independent events are fewer.
- What would disprove it: average net result <= 0 after costs; or no better than the same coin 24h earlier/later; or the same 72h-high break WITHOUT the 14-day fall works as well (then it is ordinary trend following and trapped shorts are irrelevant); or profit only from one year or one coin; or fewer than about 150 events.
- Main rival explanation: in a falling market, holders who are stuck sell into every bounce, so the break fails and this loses.
- Not a repeat: panic-hour-long buys right after a crash hour; this buys strength, days later, and the forced traders are short sellers, not longs. round-number-sweep-fade bets against a failed break of a round price; this goes with a confirmed break of a recent high, with no round number. No funding or calendar is used.
- Data needed: 1h candles only, one coin at a time. No BTC reference needed.
- Source: https://www.newyorkfed.org/research/staff_reports/sr150 (known only from the search summary noted in the card above, not read in full) says moves tend to continue for hours after stops are hit, in 1990s currency markets. https://www.bybit.com/en/wiki/article/bitcoin-short-squeeze-how-it-affects-btc-price/ (seen in search summary only; an exchange's teaching page, not evidence of profit) describes forced short closing as buying that feeds itself. The two-week fall, the 72h high and the 24h holding time: general reasoning, unverified
- Written at: 2027-01-02 00:52 UTC

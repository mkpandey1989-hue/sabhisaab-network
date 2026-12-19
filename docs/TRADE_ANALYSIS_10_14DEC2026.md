# Delta trade analysis 10-14 Dec 2026 — SIRF SEEKH (strategy kuch nahi badli)

66 LIVE trade (69 mein se 66 ka bot ka apna MFE/MAE mila). 1R = us trade ka asli SL-nuksaan (median ₹17).
Tareeka: bot ki ENTRY_REPORT (trade ke andar sabse achha/bura R, exit ke 30 min baad tak). Tick data nahi — sirf ishara.

## Exit ka niyam alag hota to
| Niyam | Net ₹ | Jeet | Agar exit ke baad bhi chalta |
|---|---|---|---|
| **Asli (CTC + trail + manual)** | **−170** | 19 | — |
| Fixed 0.5R target | +105 | 38 | +165 |
| Fixed 1R | +82 | 21 | +153 |
| **Fixed 1.5R** | **+123** | 13 | +231 |
| Fixed 2R | +116 | 8 | +253 |
| Fixed 3R | +38 | 2 | +111 |
(Kisi trade mein target aur SL dono nahi chhue — kram ka shak nahi.)

## Kahan se nuksaan
| Dekho | Trade | Net ₹ | Jeet |
|---|---|---|---|
| Sirf LONG | 49 | −166 | 12 |
| Sirf SHORT | 17 | −3 | 7 |
| 1m | 8 | −53 | 2 |
| 5m | 27 | −59 | 9 |
| **15m** | 15 | **+56** | 5 |
| 30m | 8 | −35 | 2 |
| 60m | 7 | −44 | 1 |
| 15m + 30m | 23 | +21 | 7 |
| AKEUSD | 7 | −91 | 0 |
| EVAAUSD | 11 | +25 | 4 |
| EDENUSD | 11 | +16 | 4 |

- 21 trade 1R tak gaye, jeete sirf 19. 15 trade shuru se hi ulte (0.3R bhi nahi).
- 4 trade CTC (~0) par bahar, baad mein +1R gaye. 4 trade SL ke baad 30 min mein +1R wapas.
- Fees kul ₹90.

## Matlab (sirf ishara, faisla owner ka)
Is 5 din mein 0.5R-2R ka fixed target CTC+trail se behtar raha; 15m sabse achha, LONG aur AKEUSD sabse kharab.
Sirf 66 trade + jhatke wala din = pakka nahi. Strategy badalne se pehle aur din ka data + paper par test.

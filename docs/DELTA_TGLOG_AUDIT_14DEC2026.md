# Delta tglog audit — 10-14 Dec 2026 (LIVE, owner ke 10 Dec ke niyam) + FIX (14 Dec raat) — Claude
Source: vm-bots branch `tg-logs`, `tglog/delta/2026-12-10..14.md`. STRATEGY NAHI BADLI.

## Ginti (10-14 Dec)
72 exit: 19 munafa, 40 nuksaan, 13 ~barabar; net ₹-155.55. Wallet ₹242 (10 Dec) -> ₹31.75 (14 Dec 22:27, risk ₹50 se kam).
Exit: EXCH_STOP 40, SL 21, MANUAL 10, TRAIL_LOCK 1 (10 Dec 05:33, purana code).

## Sahi chala (jaancha)
Koi trade set risk se zyada nuksaan mein nahi; Delta milaan har trade ₹1 ke andar; INVARIANT 0; CTC 29 baar sahi;
10 Dec ke baad bot ne khud kabhi band nahi kiya; entry candle close ke 1-3 sec mein (56/60).

## Kami -> ilaaj (fix16dec + fix16dec_v2, VM par 14 Dec 22:28 / 22:42 laga, delta + nifty 25 sec stable)
| # | Kami (saboot) | Ilaaj |
|---|---|---|
| D11/D12 | 69 mein 49 entry set risk ke 80% se kam (13-14 Dec risk ₹50 par SL nuksaan ₹6-18) - wallet/margin chhota; bot phir bhi "R ₹50 ke hisaab se" + "sab niyam ke andar" likhta | IOC sandesh "⚠️ QTY SEEMIT x/y - asli risk ~₹ (N%) + wajah"; TRADE CHALU mein asli %; niyam jaanch mein % (din mein 1 Telegram) |
| D13v2/D13b/D14 | 14 Dec 02:06-02:21 ulti book (ask atka) - 13 sandesh; doctor "koi galti nahi" | ob_l1 ka taaza bid/ask 5s ticker se nahi dabta; ulta = WS bhaav hata + REST taaza; sandesh ghante mein 1; doctor 'khud ilaaj' mein; entry mein ulta WS bhaav kabhi nahi |
| D15 | "RISK_RUPEES: 0.*** -> 1.***" | ₹ mein |
| D16 | worker EXIT "Bal ₹97" jabki asli ₹184 | LIVE mein Delta ka asli wallet |
| D17 | 13 Dec 06:30-06:45 API 0.36-0.6s, 4 entry 6-7 sec late, chup | ARM par "API dheema" |
| D18/D19 | doctor "-2s se chup"; wallet ki 2 chetavni ek saath | asli gap; 1R se kam = sirf ek |
| T1 | tglog mask lambe dashamlav ko '***' karta | sirf asli lambe id (delta_pro + pro_core) |

Tests: t16 13/13 naye (purane code par fail = kami saabit); c11/c15-c21, t15/t15b/t15c pehle-baad same;
dgolden: trade/qty/net hubahu, sirf EXIT ka "Bal" text badla (D16, jaan-boojh kar).
VM par D13 pehli baar "ANCHOR 0" - VM ki `_data_check` line fix14dec ne badli thi. v2 = `def` line lapet kar (marker FIX16DEC-DATA2).

## Baaki (owner ka faisla / agli baari) -> `docs/SAB_PENDING.md` section 3-4
- Trail SL jhatka (13 Dec AKEUSD 05:30: naya SL 0.0005717 bhaav ke paar, Delta ne mana kiya, purana 0.0005735 laga raha, ₹18.70 nuksaan;
  INITUSD 16:20: wahi haal, par bhaav wapas aaya, +₹2.55). Raaste A/B/C - sirf A strategy ko hubahu rakhta.
- 1m stop slippage (₹2-3, 3 baar) = bazaar; help `long 5 eth` vs asli `long ethusd 5`; order WS 6 baar/din; 10 Dec "BINA BATAYE" 1 baar.

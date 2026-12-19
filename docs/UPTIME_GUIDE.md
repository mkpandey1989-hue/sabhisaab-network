# Uptime Robot — poora tareeka (15 Dec 2026)

## Pehle ye lagao
`fix17dec.zip` (VM bot) — Nifty app HEAD ka jawab deta hai. Iske bina Nifty monitor par **501** aata rahega
(Uptime Robot free plan HEAD bhejta hai, Nifty sirf GET samajhta tha). Baar-baar delete/add karne se ye theek nahi hota tha.

## 1. Purane SAB monitor hatao
1. uptimerobot.com → login → **Monitoring** (dashboard).
2. Har purane monitor (Niftybot, n1 wala, chart wala, koi bhi) par: naam par tap → upar **⋮ / More** → **Delete** → confirm.
3. Jab tak list khaali na ho.

## 2. Naye 4 monitor (har ek ke liye "+ New monitor")
| # | Monitor type | Friendly name | URL | Aur |
|---|---|---|---|---|
| 1 | **Keyword** | VM - saare bot | `https://k4-a735262b.sabhisaab.com/health` | Keyword: `SAB_THEEK` · Alert when: **keyword NOT exists** (doesn't exist) |
| 2 | HTTP(s) | Nifty app | `https://n1-a735262b.sabhisaab.com/health` | — |
| 3 | HTTP(s) | Delta app | `https://d2-a735262b.sabhisaab.com/health` | — |
| 4 | HTTP(s) | Website | `https://sabhisaab.com/` | — |

Har monitor mein:
- Monitoring interval: **5 minutes** (free).
- Alert contacts: apna email tick (Telegram chahiye to: **Integrations** → Telegram → bot se jodo, phir yahan tick).
- **Create monitor**.

Chart ka alag monitor NAHI chahiye — monitor 1 (SAB_THEEK) mein nifty-chart service shamil hai.
Monitor 1 laal = koi bot / VM / disk / sabhinet ki dhadkan gadbad — VM bot (Chowkidar) mein `/health` ya report card dekho.

## 3. Jaancho
5-10 minute baad sab **Up (hara)**. Nifty par 501 = fix17dec abhi laga nahi. 503 = Nifty ka loop atka (Chowkidar khud uthata hai).
VM bot mein `/uptime` = yahi bhara hua form (asli host naam ke saath).

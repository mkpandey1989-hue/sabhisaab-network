# SAB_PENDING — SAARE system ka haal + khule kaam (ek jagah) — Claude, 15 Dec 2026 dopahar (v3.9.15)

> Koi bhi AI / developer: `docs/AI_START.md` ke baad YAHI padho. Kaam karo to yahin ✅ karo + tareekh likho.
> Bot ki apni roz ki list: `docs/PENDING.md` (bot ke DB se). Ye file us list ko nahi dohrati.
> Saare bot ki chat (30 din): sabhinet `docs/CHAT.md` (+CHAT_2/3); Nifty / Delta / Chowkidar = vm-bots branch `tg-logs` -> `tglog/<bot>/<din>.md`.
> Shaam 21:10 ki GALTI REPORT: `tglog/chowkidar/` + VM `~/STATUS_ALL.md`. VM ki poori copy roz 02:40 -> vm-bots `main`.

## 0. PAKKE NIYAM (owner) — kabhi mat todo
1. Strategy / entry / SL ki jagah (candle low/high) / CTC / trail / 10 sec button window — owner ke "haan" ke bina KABHI nahi. Pehle sirf BATAO.
2. Khule trade, Nifty market (09:13-15:32), sabhinet video slot ke beech restart NAHI. Delete kuch bhi owner ki pushti ke bina NAHI.
3. Secret / token / password GitHub ya chat mein KABHI nahi. Branch `claude/v348` KABHI mat mitao. Backup file WhatsApp/Drive par nahi.
4. App ki screen ka UPAR wala hissa (Delta + Nifty) waisa hi — naya sab NEECHE.
5. Purana chal raha / Gemini jo samajhta — mat chhedo, sirf jodo. Naye kaam owner ke "final" par ek saath.
6. Delta LIVE: trade UNLIMITED, sirf din ka LOSS CAP rokta hai. KILL SWITCH (apne-aap rokna) = owner faisla 15-Dec: **OFF**.
7. Trail SL jhatka (naya SL bhaav ke paar) = owner faisla **A: jaisa hai** (purana stop rahe, bot khud band nahi).
8. Trading/Chowkidar/chart fix = fix pack ZIP (`apply_*.py`) -> SIRF VM bot (Chowkidar). Website ZIP -> sabhinet. sabhinet code -> sabhinet ZIP.
   GitHub Actions minute 31 Dec tak khatam = sab ZIP se Telegram par.
9. Fix pack anchor: stable `def` line par lapeto; marker kabhi doosre marker ka shuruaati hissa nahi (LESSONS 60-61).
10. Bot ke SANDESH ka text badla to pehle `~/dpro_selftest` (Delta) / `~/pro_selftest` (Nifty) golden se jaancho —
    subah 08:30 ka DEMO self-test wahi golden milata hai; text badla = FAIL = (kill switch ON ho to) trade band (LESSONS 63).

## 1. AB TAK HO CHUKA (pakka)
- sabhinet v3.9.13 chalu (galat ZIP website par nahi). GitHub ki 8 purani branch `archive/*` tag ke saath hati.
- Chowkidar v5.3.4 chalu (14-Dec 22:30): app install + fingerprint + Telegram link + password, /health SAB_THEEK.
- fix14dec, fix15dec (v1-v3), fix16dec + v2 VM par lage (14-Dec raat).
- Website: 516 mein 500 index (97%). Naye 8 page sirf naye (technical sab theek). 7 purane tool page = owner: rehne do.

## 2. IS ZIP-SET MEIN (15 Dec) — owner bhejega ek saath
| File | Kisko | Kya |
|---|---|---|
| `fix17dec.zip` | VM bot (Chowkidar) | Delta + Nifty (neeche) |
| `chowkidar_v5.3.6.zip` | VM bot (Chowkidar) | Delta stop nigraani, app fingerprint pehle, Uptime guide |
| `sabhinet_v3.9.15.zip` | sabhinet bot | sirf docs (ye file + audit + guide) + raat wala test theek (3.9.14 ka sab isme) |

### fix17dec — DELTA
- **LIVE trade mana ki JAD (15-Dec)**: fix16dec D16 ne EXIT ke "Bal" text ko badla -> subah ka DEMO self-test (golden) 2/7 FAIL -> certificate FAIL
  -> "naya trade band". Galti Claude ki. Ab asli wallet sirf coin WORKER mein; main ka sandesh purana -> self-test **7/7 PASS** (VM wala dgolden se jaancha).
- **KILL SWITCH** `killswitch` / `killswitch on|off` — default **OFF**: 3 din chup / self-test FAIL / certificate FAIL par trade NAHI rukta (ghante mein 1 chetavni).
  Hamesha chalu: din ka loss cap (+kai coin cap), aapka lockdown, option = sirf BUY, ek coin par ulti direction mana. App Suraksha card mein dikhta.
- Suraksha card (app NEECHE): trail-jhatka laal, stop-qty jaanch, doctor, kill switch. Upar kuch nahi badla.
- Stop qty = position qty (har 30s, 2 baar farak = usi bhaav par poori qty ka stop; SL ki jagah kabhi nahi).
- App "TG" chip jhootha laal band (ab sirf asli fail/ban).
- Command har tarah: `long 5 eth` = `long eth 5` = `eth long 5` = `eth l5` = `l5 eth`, 1h/4h/1d bhi; main coin = `long 5`. Shak = waisa hi.
- `tap eth` / `eth tap` = ek-tap Telegram button (doosra coin chalu hone par khud bhi). Help ka galat `long 5 eth` theek.
### fix17dec — NIFTY (Delta ki nakal, strategy same, purana kuch nahi badla)
- 1h (60m) timeframe (Dhan 1/5/15/25/60 deta hai; 4h/1d/1w NSE mein nahi — 15:30 bazaar band). Upar ki patti 1/5/15/30 hi, button NEECHE.
- `buy call 1h`, `tap` / `tap reliance` ek-tap button. ARM par Dhan API dheema chetavni. TRADE CHALU mein asli SL-nuksaan %.
- Suraksha card NEECHE, TG chip/sehat jhootha laal band.
- **Uptime Robot 501 ki JAD**: Nifty web server HEAD nahi samajhta tha -> ab HEAD = 200 (`/health` atka = 503).
- Roz 07:30 "FILE INTEGRITY BADLI" jhootha alarm (fix pack ke baad) -> fix pack ab naya hash likhta. Roz 06:30 "NAYA port 8004" (Chowkidar app) -> apne port 8001-8004 naye nahi.
### Chowkidar v5.3.6
- **Delta stop nigraani (suraksha 1+2)**: har minute (sirf LIVE) Delta ki asli position vs stop. ~100s stop nahi = Telegram + ntfy.
  Delta BOT band/atka + ~3 min = bot ki trade file ke SL par reduce-only AAPAT stop (bot wapas = apna stop, aapat wala khud hata;
  position khatam = bacha aapat stop hata). Kabhi market se band nahi, SL ki jagah kabhi nahi. Report card mein line.
- App: login page khulte hi FINGERPRINT; login phone/Chrome restart tak (session cookie, server 30 din);
  "already registered" (InvalidStateError) = "pehle se juda ✅" (galti nahi).
- `/uptime` = 4 monitor ka bhara form (Nifty/Delta `/health`).

### Jaanch (15 Dec)
- Delta: VM self-test golden LIVE 7/7; poora golden (39) pre-fix vs naya [dekho LAST_AUDIT]; naye test t16 13/13, t17 17/17, kill switch 9/9; purane c11/c15-c21, t15* PASS.
- Nifty: naye t17n 15/15 (harness ka chat-id mask theek kiya); poora suite pehle-baad [LAST_AUDIT].
- Chowkidar: 54 + 26 + 16 + suites PASS, preflight OK, self-audit 394/396 (2 = sandbox token/chat-id).
- sabhinet smoke 800/0.

## 3. OWNER ke kaam (aap) — upar se
1. 3 ZIP bhejo (upar ka kram): pehle `fix17dec.zip`, phir `chowkidar_v5.3.6.zip` (VM bot) | `sabhinet_v3.9.15.zip` (sabhinet).
2. Delta bot mein `killswitch` likh kar dekho = OFF. `selftest` likho -> 7/7 aana chahiye.
3. Uptime Robot: `docs/UPTIME_GUIDE.md` (purane SAB hatao, 4 naye).
4. Chowkidar app: kholo -> fingerprint khud aayega. "already registered" aaye = juda hai.
5. Delta wallet ab ₹19,032 (15-Dec 13:23) — theek. Risk ₹500.
6. Search Console 8 URL Request Indexing; `website_link_fix.zip` sabhinet ko (agar nahi bheja).
7. Laptop backup Task Scheduler (ek baar); Gemini billing faisla.

## 4. AI / DEVELOPER ke kaam (priority)
- **P1** Nifty: Delta ke baaki feature jo Dhan API se ho sakte (stop-qty jaanch LIVE Dhan SL par, data jaanch, Chowkidar jaisi Dhan position nigraani) —
  Nifty abhi PAPER; LIVE se pehle asli Dhan par jaanch zaroori (bina test LIVE order code nahi).
- **P1** Delta: mode live<->paper par ~3-5 sec restart JAAN-BOOJH kar hai (paper/live ka paisa-hisaab alag file) — owner chahe to
  bina restart badalna (bada kaam, paisa milne ka khatra = pehle sim). Abhi: restart "BAHAR SE" gina jata hai, crash nahi.
- **P2** Delta order WebSocket roz ~6 baar tootna (REST se chalta) - jad. Delta "BINA BATAYE band" 10-Dec 12:47 (journal).
- **P2** "qty kam kyu" seedha jawab (fix14dec D2 VM par hai - pakka karo). sabhinet /jawab deploy + CLS 0.47, IG container, Blender 5, thumbs.json.
- **P3** Website naye page index: intezaar (content theek). `docs/PENDING.md` ke purane developer kaam.

## 5. JAANKARI (kaam nahi)
- Trade analysis 10-14 Dec (sirf seekh, strategy NAHI badli): `docs/TRADE_ANALYSIS_10_14DEC2026.md`.
- Kai coin: max 5 coin, har coin alag risk/SL/CTC/trail/stop; usi coin par doosra = add-on (munafe mein); ulti direction mana;
  din ka cap saare coin milakar; wallet ek. Delta TF: 1m 5m 15m 30m 1h 4h 1d 1w. Nifty TF: 1 5 15 30 60.

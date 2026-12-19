# AUDIT 14 Dec 2026 - poore VM ke SAARE bot (Claude, senior-manager audit)

Owner (14 Dec 15:31): "Chowkidar, Delta, Nifty, chart, sabhisaab - sabki chat bariki se padho, kami alag-alag theek karo, ek
combined bhi dekho (galat report, ulta function), strategy same, GitHub ke minute 31 Dec tak khatam - laptop command / ZIP do,
permanent fix".

Kya padha: VM audit (14 Dec 15:30), sabhinet `docs/CHAT.md` (30 din) + QUERIES + ESCALATE, Nifty bot Telegram log 2-14 Dec
(551 owner sandesh), Delta bot log 2-14 Dec (1357 owner sandesh, 1.5 MB), vm-bots repo (Nifty/Delta/chart/Chowkidar code,
systemd, cron). Chowkidar ki apni Telegram chat ka log VM se bahar nahi aata - uska audit code + VM audit se.

## 1. Kya mila aur kya theek kiya (har bot alag)

| # | Bot | Kami (saboot) | Theek (kahan) |
|---|---|---|---|
| S1 | sabhinet | VM audit: `ntfy poll ... Max retries exceeded` **4779 baar / 3 din** - har 30 sec galti, log bhar raha | `backup.poll`: galti par 30s→60→…→15 min, log mein pehli baar + har 30 min ek line, theek hote hi 30s |
| S2 | sabhinet | YPP report: "Shorts **0 views** / 90 din" har channel par, jabki hafte mein 283 views. API `creatorContentType` ka naam 'SHORTS' se milate the - dusra roop aaya to Shorts 0 + Shorts ke minute watch-hours mein jud gaye (dono galat) | `ypp._ctype` (koi bhi 'short' = SHORTS), Shorts na mile to saaf likhta hai; API ke naam state `ypp_ctypes` mein |
| S3 | sabhinet | `top comment: comment thread could not be created due to insufficient permissions` **25 baar / 3 din**. Jad: video schedule (publishAt) par upload = publish tak PRIVATE; comment turant = 403. Website link wala pehla comment schedule wali kisi video par nahi laga | `pipeline.comment_later` + `comment_q_tick` (har minute): publish ke 3 min baad comment, galti par 10 min, max 3 koshish |
| S4 | sabhinet | VM audit 🟡 "nifty-live 76 baar restart" - ye bot ke APNE restart (update/setting/Ravivaar) hain, systemd unhe bhi ginta hai. Sirf sabhinet ko chhoot thi | `vmaudit`: har service par sirf asli crash (status=1-9/killed/core-dump) 3+ ho tab 🟡 |
| S5 | sabhinet | 10 Dec: "Kitne schedule video hai aaj" → "Kal kitni thi" par bot ne ulta sawal poochha (QUERIES khula) | `localask`: 'kal kitni video' + 10 min ke andar 'kal kitni thi' = kal ki video/traffic |
| S6 | sabhinet | 11 Dec "What'app post" → "API nahi" (QUERIES khula) | `sawalpost` WhatsApp spelling (what'app, whatapp, whatsaap...) |
| S7 | sabhinet | Ek hi subah 3 alag index ginti: GSC 06:53 "509", Bing report 08:00 "514/534" (daily.json ke hatye/purane URL milakar), 11:40 "514 / baaki 28" | `idxlink.counts()` - teeno ek hi aadhaar (LIVE sitemap + aaj ki taaza Google jaanch) |
| N1 | Nifty | EOD WRAP 15:45: NIFTY/BANKNIFTY/SENSEX sab **+0.00%** aur gap **-1.28%** (subah -0.50%). Dhan `ohlc.close` 15:29 ke baad = AAJ ka close | fix14dec N1: subah ka pichhla close yaad (`pro_mkt_pc.json`, restart ke baad bhi). Jaancha: 11 Dec data par ab +0.79% / gap -0.50% |
| N2 | Nifty | Ravivaar 12:55 "saaf restart" (137s band) jabki Shanivaar 23:31 ko naya start ho chuka - owner ki shikayat "bot din mein kai baar restart" | fix14dec N2: 36 ghante ke andar naya start = Ravivaar restart nahi |
| D1 | Delta | "DATA JAANCH: bid >= ask (ulta book)" 14 Dec raat **har minute** (alert key mein bhaav tha - number badla = naya alert) | fix14dec D1: pehle taaza REST quote, ek symbol par 6 ghante mein 1 alert |
| D2 | Delta | 11 Dec 15:48 owner: "bot bhai qty kam kyu aa rhi hai" → "Samajh nahi aaya". Asli wajah: Delta fund ₹106-190, leverage SL-doori se (liquidation SL se door) = margin-cap (jaise EVAAUSD risk ₹100 par 21 ho sakti thi, 7 mili) | fix14dec D2: bina AI 'qty kyun' jawab (risk wali qty vs mili, fund/leverage/orderbook wajah), coin worker ka bhi |
| C1 | Chart | `chart_maint.sh` roz 01:00 chart restart - Delta 24x7 chart se trade hota hai | fix14dec C1: sirf RAM 220MB+ (MemoryMax 300M) par restart |
| K1 | Chowkidar | Shanivaar 23:30 `apt upgrade` → Ubuntu needrestart dono trading bot restart karta ("Chowkidar ka Shanivaar weekly restart" log). Reboot shield sirf 45 sec ka journal dekhta tha - ghanton khula Delta LIVE trade "khaali" dikhta | Chowkidar 5.2.5: apt `NEEDRESTART_SUSPEND=1`; khula trade = bot ki file (`~/pro_trade_*.pkl`, `~/deltabot/**/dpro_trade_*.json`) - reboot/file-upgrade restart dono ruk jaate |

## 2. Combined (saare bot ek saath) - jo ulta / takraav mila
1. **Restart ki teen alag wajah ek hafte mein**: Chowkidar apt (Sat 23:30) + Nifty Ravivaar restart (Sun ~12:55) + chart roz 01:00. Teeno ab band/zaroorat par (K1, N2, C1).
2. **Galat ginti / galat report**: YPP Shorts 0 (S2), EOD % 0 (N1), index 3 number (S7), VM audit restart 🟡 (S4). Sab ek hi aadhaar par.
3. **Har minute ka shor**: ntfy poll (S1), Delta ulta book (D1). Dono dheere/ek baar.
4. **Bot owner ki baat nahi samjha**: Delta 'qty kam kyun' (D2), sabhinet 'kal kitni thi' + "What'app" (S5, S6).
5. **Pehle se theek (dobara nahi chheda)**: Nifty "F&O segment active nahi" (10 Dec, 'E, D, C, M' = D derivative) - pro-11.8.1 se nahi aaya. Chart Next/Prev (11 Dec maanga) - laga hua.

## 3. Jo sach hai par code ki galti NAHI (owner ki jaankari)
- **Delta fund kam**: balance ₹190 (11 Dec) → ₹62 (14 Dec 00:00). Risk ₹50-100 par poori qty ke liye fund chahiye - isliye qty kam aati hai.
- Dhan/Delta WebSocket din mein 5-6 baar tootta - REST se kaam chalta raha (network). Telegram seedha raasta kabhi-kabhi relay par jaata - khabar nahi rukti.
- sabhinet 2.9 GB RAM (awaaz/model) - 9 GB khaali, theek. Disk 12%.
- Suraksha: SSH password band, root login band, fail2ban 20 ban, port 8001-8003 bahar se band ✅. 3 security update + kernel reboot baaki (owner).
- `carve` (157M) / `keep` (2.7M): 30 Oct data-wipe ke baad ka recovery saaman lagta hai - owner dekh kar pakka kare, tab tak NAHI mitana.
- Chart aaj 08:52 ek baar khud gira (NRestarts 1) - wajah journal mein (owner command niche).

## 4. Kaise lagana hai (GitHub Actions ke minute khatam - sab bina GitHub)
1. **sabhinet v3.9.10** → `sabhinet_v3.9.10.zip` → @Manoj_yt_sahayak_bot → "✅ Haan, install karo" (smoke 778 ✅ install se pehle khud chalta).
2. **Chowkidar 5.2.5** → `chowkidar_v5.2.5.zip` → @manoj_vm_chowkidar_bot → "👮 Chowkidar Upgrade (ZIP se, Auto-Rollback)" (bazaar band ke baad).
3. **Nifty + Delta + chart** → `fix14dec.zip` laptop se VM par, ek command (`apply_14dec.py`): backup → patch (sirf exact jagah) → syntax jaanch →
   khula trade ho to restart NAHI → restart → 25 sec stable nahi = AUTO-ROLLBACK. `--install-cron` = roz 20:55 chup jaanch (koi update file badle
   to patch wapas, loopfix jaisa). Jaanch: Nifty sim 26+39+9+27+4+6+10+17 PASS (pehle jaisa), Delta sim c11-c21 sab PASS + naya t14 6/6.

## 5. Agle AI ke liye
- `vm-bots` ki `nifty-pro` / `delta-pro` branch mein ye patch NAHI hain (Actions minute nahi). Agla "update" banane se pehle VM ki taaza copy
  (`vm-bots` main, roz 02:40) se shuru karo ya `apply_14dec.py` ke 8 patch jodo - warna update purani file laga dega (cron 20:55 wapas laga dega, par restart tak purana).
- Trading strategy/setting/SL/qty niyam kuch nahi badla - sirf report, shor, restart aur jawab.

## KABHI NAHI
- Alert ki dedupe key mein bhaav/number (har minute naya alert banta hai).
- Schedule (private) video par turant comment.
- systemd `NRestarts` ko crash ginna.
- apt upgrade bina `NEEDRESTART_SUSPEND=1` jab trading bot chal rahe hon.
- Dhan `ohlc.close` ko 15:29 ke baad "pichhla close" maanna.

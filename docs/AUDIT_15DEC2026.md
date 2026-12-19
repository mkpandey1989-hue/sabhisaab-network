# AUDIT 14-15 Dec 2026 (raat) - "SAB PENDING EK SAATH, FULLY AUTOMATIC" (Claude)
Owner ke niyam (har AI maane): purana jo chal raha / Gemini jo samajhta - MAT CHHEDO, sirf NAYA JODO. Strategy/setting nahi.
Khule trade / Nifty market / video slot ke beech koi restart-update-reboot NAHI. VM update sirf owner ki HAAN ke baad.
GitHub Actions minute 31 Dec tak khatam -> sab ZIP / fix pack Telegram se (Chowkidar 5.3 zip, tgz, 7z, rar sab leta hai).

## SAARE BOT KI CHAT / REPORT KAHAN (pehle yahi padho)
| Kya | Kahan | Kitne din |
|---|---|---|
| sabhinet owner<->bot chat | sabhisaab-network `docs/CHAT.md` (+ CHAT_2.md, CHAT_3.md) | 30 |
| Nifty Telegram | vm-bots branch `tg-logs` → `tglog/nifty/` | 30 |
| Delta Telegram + DOCTOR | vm-bots branch `tg-logs` → `tglog/delta/` | 30 |
| Chowkidar chat + roz shaam ki GALTI REPORT | vm-bots branch `tg-logs` → `tglog/chowkidar/` (REPORT line) | 30 |
| Saare bot ka haal (bina secret) | vm-bots main `home/STATUS_ALL.md` (raat 02:40) | roz naya |
| Kaam ki suchi | claude.ai project `claude/AGLA_FIX_LIST_14DEC2026.md` | - |

## Teen package
1. **sabhinet v3.9.11 (ZIP -> @Manoj_yt_sahayak_bot)** - ROADMAP `## v3.9.11`. Bot chat 30 din (roz mit rahi thi), CHAT_2/3,
   GitHub par 30 din purani AUDIT/ESCALATE apne aap hatti, ntfy IPv4, slot doctor dohra + atka 'making', raqm aakhri jaal,
   2 din purani waiting = expired, hari khabar dohri nahi, relay 3 fail ke baad, data/busy.json (Chowkidar ke liye), Quora sehat
   sawal nahi, '/login' jhootha link nahi, index line '***' nahi, Dailymotion views dobara, website daily.py GA4 realtime (ek baar).
2. **Chowkidar 5.3.0 BADA DOCTOR (ZIP -> @manoj_vm_chowkidar_bot)** - band bot 90 sec mein khud chalu (/hold wala nahi, 6 ghante
   mein 3 se zyada = owner ko), atka (port 6 min) safe ho to turant restart, sabhinet dhadkan 25 min nahi = restart, VM update
   sirf HAAN ke baad + safe samay (trade/market/video/backtest), restart ki LINE (restart_want.json), FIX PACK (archive mein
   apply_*.py), /kaam menu, /app (Control Room: 127.0.0.1:8004 + Cloudflare k4-*, password + 5-galat lock + naye IP alert,
   button sirf Telegram pushti maangte), /reportcard, /jaanch (21:10 roz) + GALTI REPORT GitHub par, Ravivaar safai, dead-man cron,
   reboot ke baad firewall turant, VM IPv4 pehle (gai.conf), 7z/rar tool, apni chat 30 din GitHub.
3. **fix15dec (fix pack ZIP -> Chowkidar)** - D3 Delta 20s jhootha ORDER alarm, D4/N4 "sab niyam ke andar" Telegram nahi,
   D5 app link din mein ek, D6 Delta 502/net pal bhar = Telegram nahi (5 baar+ ho tab), D7 'insufficient_commission' =
   "Wallet mein paisa daalo" (8-9 Dec ke chhoote trade ki asli jad yahi thi), N3 legs jhootha alarm, N5 "30 din", N6 sab-ke-liye lock nahi.

## Jaanch (3 baar)
- sabhinet smoke 792/0 (VM jaisa temp copy). Chowkidar preflight OK, self-audit 372/374 (2 = sandbox mein token/chat nahi),
  apne 38 naye test 38/0. Trading: Delta sim t14 c11 c15 c18-c21 pehle=baad, naya t15 3/3 (pehle 0/3); Nifty sim pehle=baad.

## Doosra daur (14 Dec 21:00, owner: "Gemini kehta 40% chhoota - sab karo")
- **Chowkidar 5.3.1**: /password (ya /kaam → Password reset) = Nifty+chart / Delta / Chowkidar app / SAB, dohri pushti (2 min),
  naya password usi bot ki chat mein. App par "Password bhool gaya" = Telegram pushti. Ravivaar 04:10 DRILL (encrypted backup,
  laptop backup umar, ntfy, Telegram, tunnel, firewall, dead-man, restart line, disk, Dhan token) + /drill. Report card mein Dhan token.
  Safai: purani fix script (caf/csf/apply_fixes/autostart_fix, fix14dec.zip - kisi cron/service mein nahi, 7 din+) + unit_backups.
  Shaam ki galti report mein /var/tmp ki sabse badi cheezein (2.1G ki jad).
- **fix15dec (dobara bhejo, purane patch 'pehle se laga')**: D8/N7 Chowkidar se password reset, D9 Delta Telegram seema
  (chhoti khabar hubahu 10 min mein ek, ghante mein max 40; zaroori kabhi nahi rukti) - Telegram ban (3-8 Dec) dobara na ho.
- **sabhinet v3.9.12**: "github saaf" = purani branch tag archive/* banakar hatana (button se; main + claude/v348 kabhi nahi);
  archive .tar.bz2/.tbz2/.txz + rar/7z ke liye 7z.
- Jaanch: smoke 795/0, Chowkidar 44/44 + self-audit 381/383 (2 = sandbox token), Delta t15b 3/3 + sim pehle=baad, Nifty sim pehle=baad.

## Sach mein ab bhi baaki (code se nahi ho sakta / agla daur)
- OWNER: Delta wallet mein paisa (insufficient_commission). healthchecks.io free account → /sethc <url> (VM hi band ho to email).
  Gemini billing (free seema roz khatam). Laptop par hafte ka backup apne aap (Windows Task Scheduler - ek baar setup).
- AGLA DAUR (jad dhoondhni, VM log chahiye): /jawab "atka" + deploy trigger (#5), Delta "BINA BATAYE band" (ab shaam ki galti
  report journal se pakdegi), IG container (Meta ki taraf), Blender 5 node_tree, thumbs.json, PageSpeed CLS (/jawab 0.47),
  16 page jo Google index se nikle (content kaam), Delta coin chunte "min risk" info, Delta LIVE TRADE card edit (naya nahi).

## Teesra daur (14 Dec 21:35) - suraksha + Uptime Robot + bacha hua
- sabhinet v3.9.13: galat ZIP website par nahi (bot/fix file pehchaan, nayi script/.md/bekaar .txt mana, apply_zip mein aakhri
  pahra, "Haan" se pehle file-suchi). Galti se gayi 2 file website GitHub se hatayi (commit 311b2a8).
- Chowkidar 5.3.2: /health (Uptime Robot keyword SAB_THEEK - ek monitor = saare bot + VM), /uptime (bhara hua monitor form),
  fix pack par "kahan jayega" pehle.
- fix15dec v3: D10 Delta wallet 1 trade ke risk se kam = din mein ek baar PEHLE chetavni.
- Pehle se maujood mila (dobara nahi banaya): Delta LIVE TRADE card edit hota hai + owner ke liye Telegram par nahi (dpro-3.11);
  Nifty/Delta mein Gemini "koi bhi baat -> command" pehle se; sabhinet token calendar (Threads/Pinterest/Meta/Cloudflare/GitHub,
  7/3/1 din pehle yaad) pehle se.
- Jaanch: smoke 800/0; Chowkidar 48/48 + self-audit 383/385 (2 = sandbox token); Delta t15/t15b/t15c + sim pehle=baad.

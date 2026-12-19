# AI_START - koi bhi AI / developer SABSE PEHLE ye padhe

> 🧾 **15 Dec 2026 (v3.9.15, Claude): `docs/SAB_PENDING.md` = SAARE system ka haal + khule kaam + PAKKE NIYAM (pehle yahi). Delta LIVE: kill switch OFF, sirf loss cap. `docs/UPTIME_GUIDE.md`, `docs/TRADE_ANALYSIS_10_14DEC2026.md`. fix17dec + Chowkidar 5.3.6.**
> 🧾 **SAB_PENDING (14 Dec 2026 23:10, v3.9.14, Claude): `docs/SAB_PENDING.md` = SAARE system ke khule kaam + owner ke faisle ek jagah. Delta: `docs/DELTA_TGLOG_AUDIT_14DEC2026.md`. Chowkidar 5.3.4 (app install + fingerprint), fix16dec laga.**
> 🔖 **AAKHRI AUDIT: 15 Dec 2026 raat (v3.9.11 + Chowkidar 5.3.0 + fix15dec, Claude) - docs/AUDIT_15DEC2026.md - "sab pending ek saath, fully automatic".**
> 📚 **SAARE BOT KI CHAT KAHAN:** sabhinet = `docs/CHAT.md` (+CHAT_2/3, 30 din) | Nifty/Delta/Chowkidar = vm-bots branch `tg-logs` → `tglog/<bot>/` (30 din; Chowkidar mein roz shaam GALTI REPORT) | sab ka haal = vm-bots `home/STATUS_ALL.md`. Pehle yahi padho, phir jad se fix.
> Pichhla: 14 Dec 2026 (v3.9.10, Claude) - docs/AUDIT_14DEC2026.md (SAARE bot: sabhinet + Nifty + Delta + chart + Chowkidar; GitHub Actions minute 31 Dec tak khatam = fix ZIP/laptop command se).** Pichhla: 8 Dec 2026 (v3.9.9, Claude) - docs/AUDIT_8DEC2026.md (lambi video slot, AdSense low-value ka karan).** Pichhla: 30 Nov 2026 raat (v3.9.8, Claude) - services sirf Shani/Ravi, hafte ke din 2 sawal reel, daily.json revert ki jad.** Pichhla: 26 Nov dopahar (v3.9.7, Claude) — SABSE PEHLE `docs/LAST_AUDIT.md` padho (kya kami mili, kya theek kiya, kya baaki, kya KABHI NAHI). Poora saboot: `docs/AUDIT_25NOV2026.md`. Naya audit karo to isi stamp ki tareekh + LAST_AUDIT.md badlo.

> **25 Nov 2026 (v3.9.5): `docs/AUDIT_25NOV2026.md` - senior audit (privacy sach, spam jokhim, 3 naye page ka index, chat ke mudde). LESSONS_NEVER 29-33.**

> **SERVICES (24 Nov 2026, v3.9.2 - 1030 kaam): `docs/SERVICES_HANDOVER.md` - services ka poora kaam (architecture, customer ka safar, roz ki video, KABHI NAHI, test/ZIP ka tareeka, aage ka plan). Rate/ads niyam: `docs/MARKET_RATES.md`. Services par kuch bhi karne se pehle.**

> **SABSE PEHLE (23 Nov 2026): `docs/LESSONS_NEVER.md` - jo galtiyan ho chuki, KABHI dobara nahi.**

> **v3.4.42: `docs/COMMANDS.md` = owner kya likhta hai → kaun si report.** Naya roz ka sawal jode to wahan bhi likho.

> **23 Nov 2026 (v3.4.40): `docs/AUDIT_23NOV2026.md` padho** - owner ke roz ke sawal ab `app/localask.py` (bina Gemini, asli data).
> Naya roz ka sawal jode to wahin + tests/smoke.py. `return run(...)` ab True deta hai - handler ke baad aage kuch nahi chalta.

> **17 Nov 2026: VM ke trading bot/chart/chowkidar ka code PRIVATE repo `mkpandey1989-hue/vm-bots` mein (VM roz khud bhejta). Niyam: taaza copy hamesha GitHub par - MASTER section 7.**

> **17 Nov 2026 se SABSE PEHLE: `docs/MASTER.md`** - saare account (kahan, kis naam se), roz kya-kab-kahan post hota hai, owner ke
> haath ke kaam, privacy, aur KABHI MAT KARNA. Phir `docs/PENDING.md`. Neeche ka baaki purana sandarbh hai.

> **SABSE PEHLE (12 Nov 2026 se): docs/TRAFFIC_PLAN.md** - impression/click ka plan aur agle kaam ka kram (T1, T2...). Owner ka sabse bada
> lakshya traffic hai; naya feature banane se pehle wahi kaam karo.
> 12 Nov 2026: **Claude Fable 5.2 ka poora audit** ho chuka - **docs/AUDIT_11NOV2026.md** (hissa A zaroor padho). v3.1.0-v3.1.2 + website
> W11/W12 ki ZIP bhi Fable 5.2 ne banayi (owner ne pakka kiya). Fable ke jo sudhar BAAKI hain: PENDING.md + TRAFFIC_PLAN.md hissa 5. Nateeja: naye feature nahi, focus.
> tests/smoke.py v3.1.0-3.1.1 mein naya likha gaya (43 jaanch) (GitHub par purane tests nahi the) - naya module jodo to usi mein test.

Owner: Manoj Kumar Pandey ("Manoj bhai"). Bhasha: Hinglish, chhote vaakya. Wo mobile/Telegram se kaam karte hain.
Har step poore link aur bhare hue text ke saath. Owner se roadmap/handover attach karwane ki zaroorat NAHI - sab yahin hai.

## 1. Padhne ka kram (5 minute)
1. `docs/PENDING.md` - saare khule kaam (owner + bot/AI), aage ki tareekh wale, aur jo ho chuke. Bot roz 04:00 IST likhta hai.
2. `docs/STATUS.md` - bot ka aaj ka haal (connections, schedule, uploads, website index).
3. `docs/ESCALATE.md` - jo bot khud theek nahi kar paya. Yahi tumhara pehla kaam hai.
3b. `docs/QUERIES.md` - owner ne bot ko jo kaha aur bot poora nahi kar paya ("Khule"). Inhe owner se ek baar pakka
    karke feature/command jodo. (Bot ye file kaam hote hi 10 min mein GitHub par bhejta hai.)
3c. `docs/HEALTH.md` - har brand x platform: chal raha / ruka, kyun, kya karna.
3d. `docs/KEYWORDS.md` - Google par log kya khoj kar aa rahe (roz). Page/title/naya page se PEHLE padho; 'naya' wale par
    owner se pakka karo. Ek-ek number ke alag page (5 lakh, 6 lakh...) kabhi nahi (Google scaled-content niti).
3e. `docs/CHAT.md` - owner ne bot ko jo bhi likha (30 din, secret/phone/email chhupe). Bot ki training/naye command yahin se.
4. `docs/ROADMAP.md` - poori yojana + pakke niyam (section 10 = KABHI MAT KARNA). Naya section sabse neeche.
5. `docs/HANDOVER_OWNER.md` - owner ke liye handover (kaam dene ka tareeka). `docs/HANDOVER.md` - code architecture.

Repo: https://github.com/mkpandey1989-hue/sabhisaab-network (bot, public copy, koi secret nahi)
Website repo: https://github.com/mkpandey1989-hue/sabhisaab (copy; asli source VM par ~/sabhisaab-network/data/site_repo)
Live: https://sabhisaab.com/ · Asli bot: Oracle VM nifty-a1 (140.245.x.x), systemd `sabhinet`.

## 2. Kaam kaise dena hai
- **Bot update:** ZIP (root mein install.sh, VERSION, README.md, app/, tests/, docs/). v2.5.2 se install sirf code-docs naye karta hai; bot ke roz likhe docs (PENDING, STATUS, ESCALATE, QUERIES, HEALTH, KEYWORDS, CHAT, INDEXING) install par NAHI badalte - ZIP mein unki copy purani ho to bhi chalega. tests/ ZIP mein zaroor rakho (install se pehle smoke + test_answers chalte hain).
  VERSION badhao. Owner ZIP bot ko bhejta hai → "✅ Haan, install karo" → backup + selfcheck + rollback apne aap.
- **Website badlaav:** ZIP mein repo-raaste (site/x.html, scripts/x.py). Owner bot ko → "🌐 Haan". Deploy bot khud (15 min baad).
- Kaam khatam karke `docs/ROADMAP.md` ke NEECHE naya section jodo (purana mat badlo/mitao; sirf sach mein dohra
  ya ab-laagu-nahi hatao aur us section mein likho kya hataya). Naye owner-kaam `app/tasks.py` ke SEED mein jodo
  taaki PENDING.md mein apne aap aayein; jo API se jaancha ja sake use `auto` checker do.

## 3. Pakke niyam (short - poora ROADMAP section 10)
- Trading services (nifty-live, delta-live, nifty-chart) kabhi nahi chhedna. Chowkidar sirf 'chowkidar fix' command se (owner ka dohra button, v2.1.0).
- Token kabhi chat/GitHub par nahi. Owner seedha bot ko bhejta hai; bot message mita kar VM ke secrets/ mein rakhta hai.
- Privacy policy jo kahe wahi code kare. Commenter data max 30 din, platform jodkar nahi.
- AI label har video; owner ka naam video/social par kabhi nahi; finance mein SEBI disclaimer; #ad sirf affiliate.
- Instagram par koi clickable link/UTM nahi ("link bio mein"); "comment LINK / DM" wala bulawa kabhi nahi (29 Oct 2026 ki rok).
  Apvaad (owner, 16 Nov 2026): jawab line mein SAADA 'sabhisaab.com/jawab' (bina https/UTM) likha rehta hai - meta.ig_safe_text.
- Website: .html URL nahi, _redirects nahi, din mein 10 se zyada naye page nahi, IndexNow sirf badle URL (max 10/din),
  sitemap delete nahi, Indexing API calculator par nahi, backlink kharidna nahi.
- Pakki setting (samay, topic, platform, niyam, report) bina owner ki DOHRI pushti ke kabhi nahi.
- Purani ZIP kabhi dobara nahi. Bahari audit ki har baat pehle repo se verify karo.

## 3b. Telegram ke raaste (v2.0.7)
Bot pehle seedha api.telegram.org, na chale to Cloudflare Worker 'sabhinet-relay' (app/relay.py), sab band ho to ntfy
(app/backup.py). Worker hi VM ki dhadkan dekhta hai (VM ke bina khabar). Poora haal: ROADMAP 'v2.0.7' section.

## 3c. Har baar pehle CHAT.md (owner ka niyam, 2 Nov 2026)
docs/CHAT.md = owner (👤) + bot (🤖) ki 15 din ki baat. Har AI kaam shuru karne se pehle padhe: jahan 👤 ne kuch maanga
aur 🤖 ka jawab galat/adhoora/"nahi kar sakta" tha, wo fix karo (ZIP). Kaam pura ho to docs/PENDING.md mein bot khud
hatata hai (🤖 auto) ya owner 'ho gaya <number>' se; AI apne ZIP mein naya kaam tasks.py ke SEED mein daale.

## 4. GitHub ka use
Sirf padhne ki copy. Public repo free hai; GitHub Actions cron band; bot din mein ek baar copy bhejta hai. Push fail ho
to bhi bot ka kaam nahi rukta. Koi kharcha/limit ka khatra nahi.

## 3d. Do bot, do updater (v2.1.9, 3 Nov 2026)
- sabhinet ZIP (install.sh + VERSION + app/ + docs/) -> sirf @Manoj_yt_sahayak_bot. Chowkidar ZIP (chowkidar.py + install_chowkidar.sh,
  kabhi install.sh nahi) -> sirf @manoj_vm_chowkidar_bot. Dono bot doosre ki ZIP pehchaan kar mana karte hain.
- Chowkidar sabhinet ke folder mein kabhi nahi likhta; sabhinet Chowkidar/trading ko sirf padhta hai ('chowkidar fix' hi apvaad).
- Chowkidar ka code TradingBot taraf hai; uski aakhri jaanchi copy: v5.2-SAFE-FINAL (ROADMAP 'v2.1.9').

## 3e. Sample Studio + din-plan (v2.2.0, 3 Nov 2026)
- Namoona (status "sample") kabhi upload/pending/report mein nahi. Owner ka pakka look: state brand_look; din-plan: app/weekplan.py.
- Har setting badlaav dohri pushti se. Manual: docs/SAMPLE_STUDIO.md. Bahari "v11.2.0" ZIP v2.1.0 par bani thi - kabhi mat lagao.

## 3f. v2.3.0 (3 Nov 2026)
- Naye module: design (Premium Neon - default), puzzles, sfx, vault_web (band), web_widgets (sirf draft), elite_audit (asli).
- Kabhi nakli aankde ('88% votes', '99% fail', rank) mat jodo - owner ka niyam + platform niti. Sab badlaav dohri pushti se.
- Function ke andar import ho to UnboundLocalError ka khatra: naya code likhte waqt branch-aware scan (ROADMAP v2.3.0).

## 3g. v2.5.2 (5 Nov 2026): /jawab audit fix
- /jawab page ab audit gate (force=False) se hi chadhta hai; fail par page repo mein nahi rehta, poora error Telegram + state `jawab_last_error`.
- Reel code ab 4 ank (1000-9999, bharne par 5); purane 3 ank wale code jaise the. Koi bhi code kabhi overwrite nahi (answers.record, puzzles._unique_reel_code).
- Live-check marker se (soft-404 pakadta hai), chalte hue 1 ghanta; deploy ke baad canary.py. Naye command: 'canary', 'adsense haal', 'adsense id pub-...'.
- Kabhi nahi: khud ad click, 'ad par click karo', auto-refresh, nakli traffic/views, platform ke niyam todna, kharidi hui engagement.

## 3h. v2.5.3 (5 Nov 2026)
- Naye command: 'site scan' (sirf padhta), 'ypp haal', 'jawab digest chalu/band' (dohri pushti), 'canary', 'adsense haal', 'adsense id pub-...'.
- Jawab link UTM: answers.answer_url(code, platform, brand). Instagram par kabhi link/UTM nahi. Code regex 3-6 ank (puzzles._strip_code, design.py).
- Digest chalu ho to answers.record Telegram par alag post nahi karta (digest_pending). Band ho to purana raasta.
- Site scan/uptime/YPP: kuch badalte nahi. Platform policy page dekhe bina naya feature nahi.
- v2.5.4: namoona video par callback `dl:<jid>` (studio.download) - sirf namoona; tg.video(markup=...) optional, baaki callers par asar nahi.
- v2.5.5: watchdog.py (nigrani + step-wise sandesh, sirf padhta), 'features' command, docs/FEATURES.md. Naya monitor jodo to evaluate()/net_checks() mein (key + title + steps) - dedupe/recovery apne aap.
- v2.5.6: answers.KEEP=150 (poore) + ARCHIVE=1050 (chhoti list, har code ka anchor) ; RETAIN=1200; record() purani entry se exp hatata hai. Export (5 Nov 21:20) = v2.5.5 live.

## 3i. v2.5.7 - Jawab/Video plan ki NAHI KARNA list (policy, bot kabhi nahi)
Nakli vote/%/'88% log'/'98% fail'/'1% genius'; nakli pinned comment; 'asli IQ'/genius certificate/IAS jaisa jhootha jod; daravna hook ('jail bhej sakta hai', 'muawza'); video CTA mein jawab leak;
kisi named loan app ko fake/asli batana; auto-next countdown/auto-redirect; poore-screen laal flash (1 sec mein 3 se zyada jhapak); 'million views/RPM' jaise vaade par plan; bina verify practice sawal;
Auto Ads/ad refresh/khud click/ad ke paas answer button; kisi aur ki photo se puzzle; DM/auto-comment (Instagram DM 27/28 Nov tak band). Comment likhne ke liye YouTube mein ytcomment.py ka alag login - upload token mat chhedo.

## 3j. v2.6.0 (9 Nov 2026) - poora audit: docs/AUDIT_9NOV2026.md PEHLE padho
- Instagram DM/link: default BAND (flag ig_private_reply_on, sirf owner ki dohri pushti, 28 Nov ke baad). AI ko commenter ka naam kabhi nahi.
- Bing API: website.bing_plan (roz max 30 = quota/3, priority). IndexNow ka purana niyam (sirf badle, 10/din) alag aur waisa hi.
- Galat related-link: sitescan.link_kind / autofix (bot khud). 'yahan' jaise naam galti nahi.
- /jawab: answers.jawab_table. Naya feature privacy page se pehle milao (pehle code, phir policy, dono saath).
- v2.6.1: factwatch (sarkari dar), policywatch (policy/API), kwfix (keyword FAQ). Teeno audit gate (website.apply_zip force=False) se;
  kuch bhi site par andha find-replace nahi. Naya module jodo to tests/smoke.py mein test + install.sh ki import list.

- v2.7.4: PEHLE docs/PLAYBOOK.md (audience/traffic ranneeti) aur docs/WORKPLAN.md (kya bacha) padho.
- v2.7.7: kisi bhi AI ke naye sujhaav pehle docs/IDEAS_AUDIT.md se milao - jo wahan ⛔ hai wo kabhi mat banana.
- DHYAN (v2.9.0): GitHub par wahi version hota hai jo owner ne LAGAYA hai. Agar tumhara pichhla ZIP abhi laga nahi (GitHub VERSION purana), to GitHub se reset mat karo - apne pichhle ZIP ko aadhaar banao, warna uske badlaav kho jaate hain (10 Nov ko v2.8.2 ke saath hote-hote bacha).
- v2.9.4: SABSE PEHLE docs/OWNER_RULES.md (owner ke 20 pakke niyam) - har ZIP se pehle in sab par ✅/⏳ jaancho.
- v3.2.0: Bing = sirf index-nahi page (bing_shown = Bing search mein dikha), roz 08:00 Bing report; reel mein jawab-tareeka
  har video alag (answers.apply_mech, 5 tareeke). Sahi/jaal vikalp kabhi nahi katta. ROADMAP 'v3.2.0'.
- v3.0.2: docs/WORKPLAN.md ke upar "ABHI KA HAAL" - kya ho chuka / kya baaki - wahin se shuru karo, dobara mat banao.
- v3.3.4: UK page ka dhancha ab heading ke NAAM wale id par (number nahi dikhte); bot pagequeue.fix_anchors toote '#' link theek
  karta hai; <!--ukc:..--> nishaan badla = live page source se naya roop (dateModified asli). ukgen/clean6.py = lekhak-nirdesh/keyword
  suchi hatane ke niyam - naya data aaye to pehle isi se guzaro. UTTARAKHAND_QUEUE section 12.
- v3.3.2: UTTARAKHAND_QUEUE.md section 9 (Gemini daavon ki jaanch) + 9.4 (Google-index-nahi purane page ka ilaaj). Google index
  ka haal = website repo state/daily.json (daily.py) - bot Google se dobara URL Inspection na kare (quota dohra).
  Section 10: photo ke niyam (chehra/aawaaz/number plate/pakki jagah NAHI; photo page ke saath hi site par), heading Hinglish
  sirf haath ke saanche (ukgen/headings_tpl.py) se - niyam-aadharit anuvaad mat.
- v3.3.0: Uttarakhand 264 page roz 8 (app/pagequeue.py) - PEHLE docs/UTTARAKHAND_QUEUE.md (owner ke attachment ke sujhaavon ka
  faisla bhi wahin: aggregateRating, nakli %, bulk IndexNow, Indexing API, lastmod jitter = KABHI NAHI). Naya bada content isi queue se.

## 3i. v3.4.1 (16 Nov 2026): tracking + traffic raaste
- app/trackfix.py: Consent Mode region (EEA denied, baaki analytics granted) SIRF owner ki 'tracking fix' pushti ke baad; owner-mode
  cookie + ?owner=on + H1 par 7 tap apne aap. Manual page_view resend KABHI nahi (GA4 double ginta).
- '(not set)' sawal = website.notset_report (GA4), Gemini nahi. Share kit app/sharekit.py roz 19:15 (copy-paste, bot post nahi karta).
- Pinterest page-pin roz 3 (toolpin.run(slot)). Instagram caption mein sirf saada 'sabhisaab.com/jawab' (owner ne maanga 16 Nov).

## 3h. v3.4.0 (16 Nov 2026): LinkedIn Page (Make.com) - app/linkedin.py
- Sab Hisaab LinkedIn Page par post SIRF Make.com webhook se (bot -> {"text"} -> Make -> 'Create a Company Text Post'). Owner ka
  personal profile / naya-nakli account / LinkedIn Community Management API form - KABHI nahi (poori wajah ROADMAP v3.4.0).
- Webhook URL + API key secret hain (secrets/linkedin.json). Image post abhi nahi (Cloudflare image Make tak nahi gayi).
- Roz 09:15, ek sawal + /jawab#cCODE link + 1 free tool; samay/band/chalu dohri pushti. Owner ka kaam: PENDING (SEED_V340/V342).
- v3.4.2: bot FORM field 'text' bhejta hai (JSON nahi), LinkedIn Little Text Format se bachaya text; '✅ post gayi' SIRF jab Make ka
  'Webhook response' post-ID (urn:li:...) de. Sirf 'Accepted' = pakki khabar nahi, retry nahi. (ROADMAP v3.4.2)
- v3.4.3: puzzle_q ab puzzles.q_clean se (' [' par andha kaatna = 'गोला पहेली:' adhura). Adhura sawal LinkedIn par kabhi nahi.

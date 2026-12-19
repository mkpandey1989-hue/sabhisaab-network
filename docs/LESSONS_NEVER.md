# LESSONS - jo galtiyan ho chuki hain, aage KABHI nahi (har AI/developer kaam se PEHLE padhe)

> 🔖 **AAKHRI AUDIT: 25 Nov 2026 (v3.9.5, Claude)** — SABSE PEHLE `docs/LAST_AUDIT.md` padho (kya kami mili, kya theek kiya, kya baaki, kya KABHI NAHI). Poora saboot: `docs/AUDIT_25NOV2026.md`. Naya audit karo to isi stamp ki tareekh + LAST_AUDIT.md badlo.

Owner (Manoj bhai) ka hukum, 23 Nov 2026: "audit mein jo kamiyan mili, jo aage nahi karni - GitHub par rakho taaki koi bhi AI
samjhe". Har ZIP se pehle is suchi ki har line par ✅ jaancho. Naya sabak mile to NEECHE jodo (purana mat mitao).
Saboot aur poora haal: docs/AUDIT_23NOV2026.md, docs/ROADMAP.md (v3.4.40-v3.4.43), docs/COMMANDS.md.

## A. Bot ki baat-cheet (owner ki chat)
1. **Ek sawal = ek jawab.** Handler `return run(...)` / `return tg.say(...)` ke baad aage ka code ya Gemini kabhi na chale.
   (Galti: run() None deta tha -> 'indexing link' par 3 alag jawab.) bot.run aur tg.say/alert kabhi None nahi lautate - is niyam
   ko mat todo.
2. **Ginti/haal kabhi AI se nahi.** Video kitni gayi, schedule, indexing, traffic, views, /jawab live, Gemini model - sab
   `app/localask.py` mein asli data se. Naya roz ka sawal aaye to localask + tests/smoke.py + docs/COMMANDS.md mein jodo.
3. **Gemini band = bot gunga nahi.** "Dono dimaag busy 398 min" kabhi nahi; data wale sawal bina AI chalein; baaki par chhota sach.
4. **Owner ki spelling samjho** (bakance, libk, ink, linkk, indixing, vedio, shedule, jabab, dayari, "ho gya", "What's post").
   Fuzzy button se pehle localask chalta hai ('website traffic' ko 'Website draft' bana diya tha).
5. **Lambi menu suchi har jawab ke neeche nahi** - sirf jab bot sach mein na samjhe.
6. **"Poora haal button dabao" jaisa taalna nahi** - jo maanga wahi report do (FB views = FB views).
7. **Har owner sandesh ka test:** CHAT.md ke asli sandesh bot par chala kar dekho (koi 'busy', dohra ya khaali jawab nahi).

## B. Link aur report
8. **Link kabhi aadha nahi.** Report ko `[:3900]` / `[:4000]` se mat kaato - tg.say khud line par todta hai. Chhota ansh chahiye
   to `tg.cut()` (link ke beech kabhi nahi kaat'ta). '/slug' nahi, poora https://sabhisaab.com/slug.
9. **Indexing ki EK ginti** = live sitemap: Index ✅ + Index nahi (wajah) + Naye (jaanch baaki). "Sab index" aur "baaki 18" ek
   saath kabhi nahi. '📑 Indexing' / 'pending indexing' = yahi suchi.
10. **Website doctor jhoothi wajah nahi:** title ka saancha milna = dohra page NAHI (Almora: content 3-5% milta, wahi saanche ke
    12 page index). Asli content milao + page ki umar batao.
11. **"Owner ka kaam" sirf wahi jo owner kar sake.** /jawab audit-fail jaisa bot ka kaam "AAPKA KAAM" mein nahi.
12. **Upload report sach:** YouTube 3 ghante pehle schedule (yt_pre) = pehli koshish, "♻️ dobara koshish" nahi.

## C. Niti (spam / platform policy)
13. **Engagement bait kabhi nahi** (Meta demote karta hai): caption/post/comment-reply mein "comment karo, comment mein likhiye,
    like/share/tag/follow karo, dost ko bhejo". Sawal sawal ki tarah ("Aapka jawab kya hai?"). guardtext.no_bait() aakhri filter.
    Video ke andar ka text/awaaz owner ka format hai - bina owner ki pushti mat badlo.
14. **Nakli aankda kabhi nahi** ("99% log galat", "88% votes", rank). sawalpost opener mein tha - hataya.
15. **Gemini ka banaya sawal post mein nahi** - sirf reel ka asli sawal jiska jawab website par live hai.
16. **Comment bot:** quiz reel par "C", "सी", "D🔥", "Thand" = JAWAB ("samajh nahi aaya" kabhi nahi). Sahi/galat public mein nahi
    (website par aane ki wajah khatam). Har video max 15, account roz 40, ek insaan ek jawab, 7-45 min der, 7 alag roop.
    Instagram par sirf saada 'sabhisaab.com/jawab' (https/UTM nahi).
17. **Bing ko URL ki baarish nahi** (Oct mein site dikhna band hua tha): sirf naye / Bing-ne-na-dekhe, quota ka aadha, ek URL
    14-30 din mein ek baar. IndexNow sirf badle page.
18. **GA4 mein nakli ginti nahi:** page_view dobara kabhi nahi; samay-naap ke chhote event (key event nahi) theek hain.

## D. Website / deploy
19. **Deploy video render ke peeche nahi** - alag SITE line. Git ka har kaam (ZIP, deploy, GitHub copy) ek hi `ZIP_LOCK` (RLock)
    mein - warna git index.lock takraav. (v3.4.36 ne deploy wapas WORK line mein daala tha = /jawab 15-25 min late.)
20. **/jawab: har jawab live** - "nahi dikha" alert sirf tab jab deploy line mein / chal na raha ho.
21. **Hinglish + AdSense:** suchi mein Hindi/English hain, Roman-Hindi alag nahi - guarantee kabhi mat bolo; mana ho to Devanagari roop.

## E. Gemini (free tier - dono key "Free tier", 23 Nov)
22. **Halka kaam lite model par** (comment, plan, news, bank, seo, idea, meeting), owner ki baat + script + audit bade model par.
    Wahi halka prompt 6 ghante mein dobara = cache. Hisaab: 'gemini haal'.
23. **Tareef/emoji/A-B-C-D comment par Gemini nahi** (template, seema ke andar).
24. Model ka naam / kram kabhi andaze se nahi - brain ki state se.

## F. Kaam karne ka tareeka
25. **Jo theek hai wo mat chhedo**; har ZIP mein likho kya NAHI chheda.
26. **Bahari audit (Gemini/koi AI) ki har baat pehle repo se milao** - 3.4.35-39 ke sudhaar sahi the, sirf deploy-line galat thi.
27. **ROADMAP mein literal "\n" nahi**, purana content mat mitao, naya section neeche.
28. Samajh na aaye / content-format badalna ho -> **owner se pehle poochho** (23 Nov: "ulta sidha mat karna").

## G. 25 Nov 2026 ke audit se (v3.9.5)
29. **Har naye data file ki mitne ki tareekh pehle.** `data/services/comments.jsonl` aur `dm.jsonl` mein commenter/DM ka naam + text
    hamesha reh raha tha (aur saal-bhar backup mein 400 din) - privacy page 30 din kehta hai. Naya `.jsonl` jodo to usi ZIP mein
    safai (`svc.wipe_social_pii` jaisa) + backup mein naam/text nahi + privacy page ki line. Pehle policy, phir code - dono saath.
30. **Privacy page par "koi database nahi" jaisi line tab tak hi** jab tak sach ho. Cloudflare Worker (KV) aaya to page badlo.
31. **Upload se theek pehle aakhri taala** - banate samay ke taale kaafi nahi (24 Nov: Pahadi par ek hi services kaam 20:02 + 20:12
    do baar). `pipeline.svc_twin_today`: ek brand, ek din, ek roz wali services reel.
32. **Public GitHub = koi number/secret nahi** - `updater._mask` ab 📞/mobile ke baad ka koi bhi number, '+' wala lamba number aur
    24-39 akshar ka hex bhi chhupata hai. Naye sandesh mein phone dikhe to `tests/smoke.py` ke v3.9.5 test mein jodo.
33. **Indexing sandesh mein do number nahi** - suchi (aaj Request) + "Baaki N" ka matlab saath mein (idxlink.message).
34. **Comment MAANGNA bhi bait hai** (25 Nov): "कमेंट में अपना काम लिखिए" services video se hataya - bulawa sirf website form ka.
    `svcvideo.BAN` ab comment/like/share/follow maangna rokta hai. Comment aaye to jawab dena theek hai.
35. **Meta ki kuch-der wali galti (ProcessingFailedError, 5xx, timeout) se account BAND nahi** - `igguard.transient`. Pehle 3 aisi galti =
    brand ka poora IG band ho jaata tha. Dobara koshish jaldi (10 min x 6), owner ko laal ❌ nahi, ⏳.
36. **Slot khaali kabhi nahi** - video bani nahi/fail/atki to `pipeline.slot_doctor` (har 5 min) khud dobara; owner ko "aapka kaam" sirf
    jab bot sach mein kuch na kar sake.
37. **Bonus/referral ka koi ank kahin haath se nahi** - `app/bonus.py` ek srot; website/gupt page/video sab wahin se. Referral ka record
    (referral.jsonl) zindagi bhar; bonus baaki ho to code-wale ka naam/number 90-din safai se bacha.
38. **AMP page (Web Story) mein koi bhi CSS/JS "sab page par" wala patch kabhi nahi** - `<style amp-boilerplate>` EXACT hona chahiye.
    v3.8.9 ka mobile CSS usme ghusa = 11 story "Web Story is invalid" (26 Nov). Ab `website._is_amp` se AMP page chhoda jaata hai.
39. **Hub page par editor ka note / bina link ki suchi kabhi nahi** - /uttarakhand ki 13 zile table mein 0 link the (Haridwar gayab,
    "In links ko tab tak active na karein" page par chhapa). Naya page bane to hub se link zaroor (warna Google ko "referring page: none").
40. **Auto-doctor ki "jaanch khud fail" owner ka kaam nahi** - pehle `autodoctor.heal()` + ek baar dobara; tab bhi na ho to 🤖 bot-kaam.

## H. 26 Nov 2026 dopahar (v3.9.7)
41. **State JSON mein "har dict par" key kabhi mat daalo** - `ack_all` ne alerts.json ki har dict (seen_news, open) mein `"ack": True` daala =
    daily.py 24 Nov se roz crash, Google index jaanch 2 din save nahi hui. Jis file ka dhancha doosri script padhti hai, uska `*_clean` pehle.
42. **Lambi script ka keemti nateeja TURANT save** - daily.py ka URL Inspection (quota wala) aakhir ke ek `save()` par tha; khabar hissa gira to
    sab kho gaya. Kaam ka hissa khatam -> save -> phir aage.
43. **Crash ka ilaaj karke asli file par chala kar dekho** - v3.9.6 ne `news()` theek kiya par agli line (`old_open`) wahi bool se girti thi.
    Ilaaj ke baad us asli script ko usi kharab data ke saath simulate karo (tests/smoke v3.9.7).
44. **Auto-doctor "dobara shuru" ko "theek kiya" nahi kehta jab pichhli baar bhi wahi hua** - pehle galti padho, `heal()`, phir chalao.

45. **Chalti script ke neeche repo reset kabhi nahi** (v3.9.8) - daily.py state/daily.json likh rahi thi, beech mein doosre thread ke `sync()`
    ne `reset --hard` + purani KEEP copy waapas daal di -> 29 Nov ki Google index jaanch mit gayi, suchi 28 Nov par atki, 26 naye page "jaanch
    baaki". Ab script chalte waqt reset nahi + daily.json ki purani tareekh kabhi nayi ke upar nahi.
46. **"nothing to commit" galti nahi hai** - kisi aur raaste ne wahi file pehle commit kar di = kaam ho chuka. Isse "/jawab jaanch fail" mat likho.
47. **Owner ka din-wise niyam schedule ke taale ko tode bina** (v3.9.8) - services sirf Shani/Ravi: pakka `schedule` waisa hi, hafte ke din
    ka doosra sawal-samay `pipeline.schedule(day)` mein ginti se judta hai. `schedule()` ko hamesha us DIN ki tareekh do (raat 23:30 = kal).

- (v3.9.8, 30 Nov) Test mein pakki tareekh aur code mein 'aaj' kabhi saath nahi - Somvaar/naye hafte par smoke fail = install ruka.

48. **Alert ki dedupe key mein bhaav/number kabhi nahi** (14 Dec, Delta 'ulta book' har minute) - key = galti ka TYPE + symbol + samay-khand.
49. **Schedule (publishAt) wali YouTube video par turant comment nahi** (v3.9.10) - publish tak private = 403; `pipeline.comment_later`.
50. **systemd NRestarts = crash nahi** (v3.9.10) - bot update/setting par khud exit karta hai; sirf journal ka status=1-9/killed/core-dump gino.
51. **API ke naam (enum) case/roop se mat milao** (v3.9.10, YPP Shorts 0) - normalize karo, aur na mile to "0" nahi, "data nahi" likho.
52. **apt upgrade trading bot ke saath = NEEDRESTART_SUSPEND=1** (Chowkidar 5.2.5) - warna Ubuntu khud bot restart karta hai (khula trade bhi).
53. **Dhan `ohlc.close` 15:29 ke baad = aaj ka close** (Nifty EOD +0.00%) - pichhla close subah yaad rakho.

54. (15 Dec) Log/chat file padhne wala function file ko KAATE nahi - updater._rows ne 'kal tak' kaat kar 30 din ki chat roz mitayi.
55. (15 Dec) Retry ka "dohra" bachao: queue mein gaya kaam abhi job nahi bana - 5 min baad dobara bhejna = koshish kharch (slot doctor).
56. (15 Dec) Exchange ka 4xx/5xx = "code galti" nahi. Pehle pehchano: paisa kam (owner kaam), server 502 (pal bhar), net toota.
57. (15 Dec) VM par IPv6 raasta nahi -> har library IPv4 pehle (gai.conf / netfix) - warna "Network unreachable" hazaaron baar.
58. (15 Dec) Restart sirf EK jagah se (Chowkidar) aur sirf safe samay - khula trade / Nifty market / video slot / backtest dekh kar.
59. (14 Dec) 'Chal raha hai' jaisa process ka jhanda (thread chalu) state FILE mein kabhi nahi - restart ke baad jhootha sach (Chowkidar app 502).
60. (14 Dec) Fix pack anchor kisi beech ki line par nahi - VM par pehle ka patch wahi line badal chuka hota (fix14dec -> fix16dec D13). `def` line lapeto.
61. (14 Dec) Patch marker kabhi doosre marker ka shuruaati hissa nahi (FIX16DEC-D13 andar FIX16DEC-D13b) - warna 'pehle se laga' jhooth.
62. (14 Dec) Bot sandesh mein sach: qty set risk se kam bani to 'R ke hisaab se' mat likho - asli % + wajah.
63. (15 Dec) Bot ke sandesh ka TEXT bhi strategy-golden ka hissa hai: fix16dec ne EXIT 'Bal' badla -> subah ka DEMO self-test 2/7 FAIL
    -> certificate FAIL -> LIVE trade band. Har fix se pehle `~/dpro_selftest/dgolden.py check <bot> LIVE_` (Nifty: `~/pro_selftest/golden.py`) 100% PASS.
64. (15 Dec) Web server mein do_HEAD zaroor (Uptime Robot free = HEAD; bina iske 501 - monitor delete/add se kabhi theek nahi).
65. (15 Dec) Test harness (fakeenv/fakedelta) GitHub par masked ('***') aata - chat-id / client-id theek kiye bina sim ke saare trade test jhoothe FAIL.

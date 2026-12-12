# AUDIT 8 Dec 2026 (v3.9.9, Claude) - bot chat 23 Nov-8 Dec, index, AdSense "Low value content", kam impression

Owner (8 Dec 18:59): "last 15 din ki chat bariki se, jo page index nahi ho rahe thik karo, naye page bhi, AdSense content
quality reject ka karan, impression kam kyun - sab thik karke 100% final".

## 1. Chat se mili galtiyan (saboot = docs/CHAT.md) -> v3.9.9 mein theek
| # | Kami | Saboot | Theek |
|---|---|---|---|
| 1 | Hafte ki LAMBI video ka slot "abhi + 30 min" (01:30-02:30 par shuru). Render ke baad manzoori sandesh 02:16 aaya, "02:00 par upload" = beeta samay -> owner ko mauka nahi, video raat 2 baje public | 7 Dec 02:16/02:17 (Pahadi), 6 Dec 02:58 "02:53 par" (Suno). Company meeting 6 Dec: "long-form 0 views" | `bot.py`: slot usi din `long_slot` (default 11:00 IST, kisi sawal-slot se nahi takrata). Badalna = owner ki dohri pushti |
| 2 | Auto-doctor roz "/jawab audit mein ruka" (jhootha) | 7 Dec 09:49 - wajah "ZIP pehle se lagi hui hai... Kuch nahi badla" (sahi haal); 'nahi' shabd se galti maana | `autodoctor.jawab`: "pehle se lagi" = theek |
| 3 | CHAT.md mein page ka naam "***" ban jaata tha (Index se nikla page, site scan ke patle page) - AI audit ko URL hi nahi dikhta | 8 Dec 08:00/11:30 "Index se nikle 1: ***", 6 Dec 22:06 "*** 209" | `updater._mask`: `/path-2026-w46:` jaisa site path secret nahi maana. Asli secret ab bhi chhupta (test) |

Baaki chat: owner ke hukum (Link se traffic, Indexing link, Leads, Views) sab sahi jawab de rahe the. Services 6 Dec (Shanivaar) = sahi din.
VM audit 6 Dec: `nifty-live` 13 restart = TRADING, niyam se yahan nahi chheda (owner trading taraf dekhein).
Gemini 'gemini-3.7-flash: quota' (6 Dec) = purana P1 owner kaam (billing) - PENDING mein pehle se.

## 2. Index ka sach (website repo state/daily.json, 5 Dec + bot report 8 Dec)
472 page, 467 index. Index NAHI 12:
- 6 purane commodity tool (stopwatch, random-number, delivery-date, notice-period, fire-number, number-system) + buy-vs-rent-guide:
  Aug se "Discovered/unknown/Crawled - not indexed". Technical rok KOI nahi (index,follow, canonical, sitemap, 6-16 andar ke link,
  1500-2000 shabd). Google ka "maang/quality" faisla. Request Indexing dabane se kuch nahi hoga.
- services-list / services-demo: sales page - Google dheere ya kabhi nahi leta. Galti nahi.
- 3 naye `*-purana-pahadi-jeevan` (7 Dec live) = sirf umar (2-14 din).
- NIKLA: `/stories/sunonatak-quiz-2026-w46` (Crawled - not indexed, 3 Dec) aur `/tehri-garhwal-sarkari-seva` (Crawled - not indexed, 4 Dec).
  Dono "pehle index tha, ab nahi" = Google ne page ko kam-kaam ka maana (quiz story ~250 shabd; zila sarkari-seva = 13 zilon ka ek saancha).

## 3. AdSense "Needs attention - Low value content" (24 Nov) - asli karan, bade se chhota
Technical sab theek (about/contact/privacy/terms/disclaimer, ads.txt, robots, CMP). Karan content/site-level hain:
1. **Scaled content**: 5 mahine purani site par ~470 page; 184 Uttarakhand page sirf ~3 hafte mein (13 zile x 15 saancha, har page 3000-5500
   shabd, "Tehri Garhwal: X" jaisi same heading-suchi, ~26 min padhai). Shabd copy nahi (6-gram milan 4-7%) par DHANCHA ek jaisa = Google ki
   "scaled content" / "made for search" pehchaan. Upar se roz 8 naye (64 queue mein baaki).
2. **Commodity tool**: 169 calculator (age, stopwatch, random number...) jo hazaron site par hain - "unique value" kam.
3. **Patle page sitemap mein**: 20 weekly quiz Web Story (~210-310 shabd) + 3 UK story (91-122 shabd) - inme se 1 index se nikla.
4. **Bahut kam asli traffic**: ~40 log/din (7 din 285), 90% Facebook/LinkedIn link se; Google search se lagbhag 0. AdSense low-traffic
   site ko aksar "low value" kehta hai.
5. **Har page par "Rate List (1000+ kaam)" link** (361 page) - site ek services dukaan jaisi dikhti hai (niti-bhang nahi, par review mein kamzor).

## 4. Impression kam kyun (28 din: 266 impression, 1 click, ausat position 26)
- Google ne 467 page index kiye par RANK nahi diye (position 25-90) = site par bharosa (E-E-A-T, backlink, umar) kam - upar ke 1-3 ka asar.
- Roman Hinglish: log Google par Devanagari ya English mein khojte hain; nali page wala Hindi test (T1) 10 Dec ko naapna hai.
- Uttarakhand: 109 page dikhne lage (364 baar, 4 click) - 1-3 hafte purane, yahi sabse acchi shuruaat. Inhe samay do.
- /jawab "iska answer bataiye" jaise bekaar shabd par dikhta hai (KEYWORDS.md).

## 5. Kya NAHI kiya (owner ka faisla chahiye - bada aur website-wide)
Uttarakhand queue rokna, kam-kaam ke page noindex, quiz Web Story noindex, footer ka Rate List link - in par owner se pakka karke agla ZIP.
Nakli lastmod, baar-baar Request Indexing, bulk IndexNow, backlink kharidna = KABHI NAHI.

## 6. KABHI NAHI (naya)
Kisi bhi scheduled kaam ka slot "abhi + X min" (render lamba ho to beeta samay) · doctor mein "nahi" shabd se galti maanna · site path ko secret maan kar chhupana.

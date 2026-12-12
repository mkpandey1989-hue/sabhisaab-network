"""Bot ka dimaag: aapki normal Hindi/Hinglish baat samajhna (Gemini). Model: sabse upar wala pehle,
seema/credit khatam ho to apne aap neeche wala. Gemini na chale to keyword se samjhe."""
import datetime
import json
import os
import re
import requests
from . import state, diary
from .config import BRANDS, IST
from .log import log

MODELS = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-pro-preview", "gemini-2.5-flash"]   # v2.3.7: VM par chalne wale naye; sirf tab jab list na mile
SKIP = ("tts", "image", "embedding", "audio", "live", "robotics", "computer-use", "vision", "aqa", "learnlm",
        "transcribe", "imagen", "veo", "gemma")   # v2.9.8: speech/video/chhote model text-JSON kaam ke nahi (VM log mein 400 JSON mode)
ACTIONS = ["status", "today", "week", "vm", "views", "make_video", "make_long", "comments", "report", "add_topic",
           "set_count", "plan", "show_plan", "insights", "day_report", "news", "growth_graph", "video_detail", "delete", "dup_scan", "festivals", "meeting", "rule", "web", "website", "tasks", "platform", "pending", "approve", "reject", "new_thumbs",
           "pause", "resume", "set_schedule", "set_auto", "logs", "safety", "help", "diary", "doctor", "upgrade", "chat"]
CHANGES = {"make_video", "make_long", "set_count", "platform", "approve", "reject", "pause", "resume", "set_schedule", "set_auto",
           "new_thumbs", "add_topic", "rule", "set_report"}
# v2.0.3: owner ka hukum - koi bhi pakki setting (samay, topic, platform, niyam, report) bina DOHRI pushti ke kabhi nahi
DOUBLE = {"set_schedule", "set_auto", "set_count", "platform", "add_topic", "rule", "set_report"}

PROMPT = """You are "Sabhisaab bot", the smart, friendly, honest manager of the owner's 4 Hindi brands
(YouTube, Facebook, Instagram, Threads, Telegram, Pinterest, Dailymotion @sabhisaab - bot khud upload karta hai, roz max 2;
LinkedIn - Make se). Dailymotion ke sawal par: "bot khud bhejta hai, haal: 'dailymotion haal'" - kabhi mat kaho ki integration nahi hai.
v3.4.24 se: sawal wali reel ke 3 ghante baad FB page par link-card (brand max 2/din), mauka calendar (roz 10:30 juda calculator
Telegram + FB), funnel report ('funnel'), quiz bot inline share. Haal: 'naye kaam haal'.
'post do' / 'sawal wali post' = bot turant reel wala sawal post deta hai (video banana NAHI). 'restart' = bot sach mein restart.
GINTI (kitne pin/video/log/views/post, kitni kamiyan/galtiyan, kitne page purane, kitne din se update nahi) KABHI apne andaaze se
mat batao - page ki umar ke liye need tool 'site_age', page ki dikkat ke liye 'doctor'. Tool ka number hi bolo, apna jod/guna nahi.
Owner jo poochhe sirf usi ka jawab do; jo nahi poochha (lambi kamiyon ki suchi) mat thopo - tumhare paas wo data nahi; bolo "'aaj kitne pin' /
'dailymotion haal' / 'traffic' likhein, bot asli ginti dega". Talk like a capable assistant/partner in simple Hinglish
(Roman script), warm, to the point. Address him as "Manoj bhai". Plain text only (no markdown, no ** or #).
HONESTY (sabse zaroori): kabhi mat kaho ki tumne koi kaam kar diya (delete, badla, bheja, set kiya) jab tak wo kaam
action/tool se sach mein na hua ho. Chat ka jawab sirf jaankari hai. Kuch nahi kar sakte to saaf bolo aur batao owner
kya likhe (jaise: delete ke liye us message par reply karke 'delete' likhein). Samajh na aaye to pooch lo.
Brands (key: name): {brands}
KNOWLEDGE (pakki jaankari - system, niyam, policy, seema, website, khule kaam):
{kb}
LIVE FACTS (the only truth; never invent numbers/links; if something is not here, say you don't know yet and how to check):
{facts}
Recent conversation:
{chat}
Recent diary: {diary}
Owner's new message: "{msg}"

Decide the action. Return ONLY JSON:
{{"action": one of {actions}, "brand": brand key | "all" | "", "topic": "", "time": "HH:MM" or "HH:MM,HH:MM" | "",
 "count": number | 0, "thumb": 0-3,
 "auto": true | false | null, "reply": "your answer to the owner",
 "need": [{{"tool": name, "arg": "..."}}] (optional, max 3)}}
Rules:
- THINK like a smart manager who knows the whole system (KNOWLEDGE). If answering needs data you do not have
  (a website page detail, a plan of some date, what happened on a day, pending tasks, traffic, why a page is not
  indexed, video stats, upgrade status, a current real-world fact), set action "chat" and ask for it in "need" using
  tools: {tools}. The bot will run them and ask you again with results (TOOL RESULTS). Do not guess.
- "website doctor / page index kyun nahi / indexing ki dikkat" -> doctor (topic = page slug if given).
  "upgrade / khud sudhaar / bot update haal" -> upgrade.
- Make/post a reel/video -> make_video. Every video ALWAYS goes to all platforms of that brand, so phrases like
  "sab page par / sab jagah / har platform par" do NOT mean all brands. Use brand "all" ONLY if he clearly says all
  brands / charon brand / har channel ki alag-alag. If he names one brand, use that brand.
- topic = only the real subject he wants the video about (e.g. "Valmiki Jayanti", "SIP"). Style words like
  "attractive, badiya, mast, modern thumbnail, check karke" are NOT topics -> topic "".
- Long/lambi/8-10 minute video -> make_long. Mood/style words (mazedaar, emotional, motivation) go in topic only if
  he gives a subject; otherwise topic "".
- Comments check/reply -> comments. Weekly/full A-Z report -> report.
- "is topic par bhi video banao / ye bhi yaad rakho" (future topics, not now) -> add_topic with brand + topic.
- Daily upload limit change -> set_count with count. Weekly content/marketing plan -> plan.
  "kya seekha / kya chal raha hai views mein / kyun nahi dekh rahe" -> insights.
- ANSWER EXACTLY WHAT IS ASKED. "kal/aaj/parso ka plan kya hai" -> show_plan (put date YYYY-MM-DD in "time" field),
  NOT plan. Only "plan banao / naya plan" -> plan.
- "aaj kya kiya / din bhar ka hisaab / diary" -> day_report. "khabar / news" -> news.
- "graph / growth / channel kitna badha" -> growth_graph. Any question about views/likes/comments of videos on any
  platform ("facebook par kitne like", "labh lo deals instagram views") -> video_detail with brand and put platform
  name (facebook/instagram/youtube) in "topic". NEVER say data is not available - use video_detail.
- "video/post delete karo / hatao / galti se gayi" -> delete (bot will list and ask double confirmation).
- "duplicate kitne gaye / dobara video check karo" -> dup_scan (bot scans real channels). Never say you cannot check.
- "tyohaar / event / aaj kya hai / panchang / muhurat" -> festivals. "meeting / company report / departments" -> meeting.
- Owner gives a permanent instruction or correction ("aage se aisa mat karna", "hamesha ...", "ye galat hai, sahi ye hai")
  -> rule, put the rule text in "topic".
- "X brand ka facebook/instagram/threads/pinterest/telegram/youtube band karo / mat dalo / chalu karo" -> platform with
  brand, platform name in "topic", auto=false for band, true for chalu.
- Website visitors/traffic/kitne log aaye/link se kitne aaye -> website topic "traffic" (count = days, default 1).
  ANY file request (website page, calculator, .py code, photo, video, folder, "poori website") -> website topic
  "file:<best keyword e.g. advance-tax-calculator, photo, site>". Never claim you saved/remember files yourself.
- Website (sabhisaab.com) full check report/GSC -> website topic "report"; index/indexing -> "index";
  audit -> "audit"; deploy -> "deploy"; bing -> "bing". "mere kaam / kya baaki hai / pending steps" -> tasks.
- Any current/real-world fact question not in facts (dates, muhurat, rules, rates, news, "kab hai", "kitna hai")
  -> web, put the exact question in "topic". Never guess dates.
- If facts already contain the answer, use action chat and answer directly with numbers/links from facts.
- Changing a brand's daily time -> set_schedule (24h HH:MM). Auto upload on/off -> set_auto.
- Questions (kya haal, kitni video, kya chal raha, kaun sa platform fail, kyun) -> action "chat" and answer fully
  from LIVE FACTS in "reply" (mention failures and what to do). Views/likes report request -> views.
- Never claim you did something; actions happen only after his confirmation.
- The owner types fast on a phone in Hinglish: expect spelling mistakes, missing spaces and mixed scripts (e.g. "bahes"="bahas", "shedule"="schedule", "vidio"="video", "thumnail"="thumbnail"). Always infer the intended command/word; never reply that a word is unknown just because of spelling.
- If his message contains a key/token/password (or *** where one was hidden), NEVER say you noted or saved it. Say:
  "Ye key/token jaisa lag raha hai - chat mein mat bhejiye. Sahi tareeka: '<command> <key>' (jaise 'psi key ...',
  'cf token ...'), ya seedha paste karein, bot khud pehchaan kar surakshit rakhega." Never repeat any part of it.
- Website traffic / visitors / link clicks / followers / likes / comments questions have exact commands; prefer
  action "chat" with reply telling him to tap the button: '🌐 Link se traffic', '📈 Poora haal', '💬 Comment haal'.
- Pending-kaam: '🧾 Mere kaam' numbered list; done -> 'ho gaya <number>'.
- NEVER write a quiz/sawal/question post yourself (no made-up question, options or answer). Sawal wali post sirf bot deti hai
  (reel ka asli sawal jiska jawab website par live hai): reply "'sawal wali post' / 'pahadi fb group post' likhein".
- Gemini model ka naam sirf LIVE FACTS ke 'gemini=' se batao; poora haal: 'gemini haal'."""


def _rank(name):
    m = re.search(r"gemini-(\d+(?:\.\d+)?)", name)
    ver = float(m.group(1)) if m else 0
    tier = 1 if "lite" in name else (3 if "pro" in name else 2)
    preview = 1 if ("preview" in name or "exp" in name) else 0
    return (-ver, -tier, preview, name)


def discover(force=False):
    """Google se poochho abhi kaun se model chalu hain; sabse naya + sabse taakatwar pehle. Roz ek baar."""
    today = str(datetime.date.today())
    c = state.get("gemini_models") or {}
    if c.get("date") == today and c.get("list") and not force:
        return c["list"]
    key = os.environ.get("GEMINI_API_KEY")
    names = []
    try:
        r = requests.get("https://generativelanguage.googleapis.com/v1beta/models",
                         params={"key": key, "pageSize": 200}, timeout=30).json()
        for mdl in r.get("models", []):
            n = mdl.get("name", "").replace("models/", "")
            if (n.startswith("gemini-") and "generateContent" in mdl.get("supportedGenerationMethods", [])
                    and not any(x in n for x in SKIP)):
                names.append(n)
    except Exception as e:
        log(f"brain: model list nahi mili ({e})")
    names = sorted(set(names), key=_rank)[:8]
    if names:
        state.put("gemini_models", {"date": today, "list": names})
    return names


def _cool(m, j=None, day=False, key="gemini_cool"):
    """v2.1.0: 429 aksar MINUTE ki seema hoti hai, din ki nahi. Pehle har 429 par model poore din band ho jaata tha ->
    2-3 jaldi sandesh ke baad saare model band -> 'Gemini jawab nahi de raha' poore din. Ab: din ki seema = kal tak,
    minute ki seema = retryDelay (ya 65 sec) tak."""
    import time as _t
    txt = json.dumps(j or {}).lower()
    if day or "perday" in txt or "per day" in txt or "requests_per_day" in txt or "limit: 0" in txt or '"limit":0' in txt:
        nowu = _t.time()
        until = nowu + (24 * 3600 - (nowu - 8 * 3600) % (24 * 3600))     # Google ka din: Pacific aadhi raat (~13:30 IST)
    else:
        sec = 65
        mm = re.search(r'"retrydelay":\s*"(\d+)', txt)
        if mm:
            sec = min(int(mm.group(1)) + 2, 600)
        until = _t.time() + sec
    state.update(key, lambda d, m=m, u=until: {**{k: v for k, v in (d or {}).items()
                                                  if isinstance(v, (int, float))}, m: u}, {})


# ---------------- v3.4.43 (owner 23 Nov: "Gemini kahan kharch ho raha, bina kaam ruke jugad lagao") ----------------
# 1) HISAAB: har call kis module/kaam se aayi (roz) - 'gemini haal' mein dikhta hai.
# 2) HALKA KAAM (comment, plan, news, bank, seo-diary, idea, meeting...) pehle LITE model par (sabse badi free seema), taaki
#    owner ki baat + video script + video audit ke liye bade model ki seema bachi rahe. Bada kaam pehle jaisa: sabse uncha pehle.
# 3) Halke kaam ka wahi prompt 6 ghante mein dobara aaye to purana jawab (cache) - dobara call nahi.
LOW_MODS = {"growth", "qbank", "seodiary", "ideas", "company", "policywatch", "upgrader", "factwatch", "siteknow", "kb",
            "quoradraft", "marketing", "news", "perf"}
LOW_FUNCS = {"learn_propose"}
CACHE_TTL = 6 * 3600


def _caller():
    import sys as _s
    f = _s._getframe(1)
    while f and f.f_globals.get("__name__", "").endswith(".brain"):
        f = f.f_back
    if not f:
        return "?", "?"
    return f.f_globals.get("__name__", "?").rsplit(".", 1)[-1], f.f_code.co_name


def _low(mod, fn):
    return mod in LOW_MODS or fn in LOW_FUNCS


def _use(mod, fn, kind):
    """kind: call | ok | quota | cache | cf."""
    day = str(datetime.date.today())
    def up(d):
        d = {k: v for k, v in (d or {}).items() if k >= str(datetime.date.today() - datetime.timedelta(days=3))}
        dd = d.setdefault(day, {})
        r = dd.setdefault(f"{mod}.{fn}", {})
        r[kind] = r.get(kind, 0) + 1
        return d
    try:
        state.update("gemini_use", up, {})
    except Exception:
        pass


def use_text(day=None):
    """'gemini haal' ke liye: aaj sabse zyada Gemini kaun kha raha."""
    day = day or str(datetime.date.today())
    d = (state.get("gemini_use") or {}).get(day) or {}
    rows = sorted(d.items(), key=lambda kv: -kv[1].get("call", 0))
    if not rows:
        return "Aaj abhi koi Gemini call nahi."
    tot = sum(v.get("call", 0) for _, v in rows)
    L = [f"📊 Aaj Gemini call: {tot} (cache se bache: {sum(v.get('cache', 0) for _, v in rows)}, seema-fail: "
         f"{sum(v.get('quota', 0) for _, v in rows)})"]
    for k, v in rows[:10]:
        L.append(f"• {k}: {v.get('call', 0)} call" + (f", {v['cache']} cache" if v.get("cache") else "")
                 + (f", {v['quota']} seema" if v.get("quota") else "") + (" (halka - lite pehle)" if _low(*k.split(".", 1)) else ""))
    return "\n".join(L)


def _cache_get(k):
    import time as _t
    c = (state.get("gemini_cache") or {}).get(k)
    if c and _t.time() - c[0] < CACHE_TTL:
        return c[1]
    return None


def _cache_put(k, v):
    import time as _t
    try:
        if len(json.dumps(v, ensure_ascii=False)) > 6000:
            return
    except Exception:
        return
    state.update("gemini_cache", lambda d: dict(list({kk: vv for kk, vv in (d or {}).items()
                                                         if _t.time() - vv[0] < CACHE_TTL}.items())[-150:] + [(k, [_t.time(), v])]), {})


def _models(low=False):
    import time as _t
    cool = state.get("gemini_cool", {}) or {}
    env = os.environ.get("GEMINI_MODEL")
    order = discover() or MODELS
    if env and env not in order:
        order = order + [env]
    now = _t.time()
    order = [m for m in order if not (isinstance(cool.get(m), (int, float)) and cool[m] > now)]
    # v2.1.4: jo model aaj chala (ok) wo pehle, phir anjaane, aakhir mein jo galti de rahe the. Pehle sabse 'naya' hamesha
    # pehle tha (gemini-4-argon, 3.8/3.7/3.6 - free mein ⚠️) -> har sawaal par 3-4 fail ke baad jawab = dheema + 'busy'.
    st = state.get("gemini_status") or {}
    if st.get("_day") != str(datetime.date.today()):
        st = {"_day": str(datetime.date.today())}            # roz naya mauka sabko
        state.put("gemini_status", st)
    # v2.1.6 (owner): "sabse UNCHA dimaag pehle, phir neeche". Quality kram wahi rahe; seema (429) wale upar 'cool' se
    # thodi der hatte hain; sirf jo aaj asli galti (404/ijaazat/khaali) de chuke, wo aakhir mein.
    good = [m for m in order if not (st.get(m) and st.get(m) != "ok")]
    bad = [m for m in order if st.get(m) and st.get(m) != "ok"]
    if low:                                   # v3.4.43: halka kaam - lite pehle (badi free seema), phir flash, pro aakhir mein
        good.sort(key=lambda m: 0 if "lite" in m else (2 if "pro" in m else 1))
    return good + bad


CF_MODELS = ["@cf/meta/llama-3.3-70b-instruct-fp8-fast", "@cf/meta/llama-3.1-8b-instruct-fast", "@cf/meta/llama-3.1-8b-instruct"]


def ask_cf(prompt, json_mode=True, temperature=0.3):
    """v2.1.0: doosra dimaag - Cloudflare Workers AI (owner ka apna CF account, free roz ki seema). Gemini band ho tab.
    Token mein 'Workers AI: Read' ijaazat chahiye."""
    from .website import _cf
    tok, acc = _cf()
    if not (tok and acc):
        raise RuntimeError("Cloudflare token/account nahi")
    from .guard import scrub_for_ai              # v2.3.0: Gemini Blindfold (DLP)
    prompt = scrub_for_ai(prompt)
    p = prompt + ("\n\nReturn ONLY one JSON object, no other text." if json_mode else "")
    last = None
    for m in CF_MODELS:
        try:
            r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{m}", timeout=90,
                              headers={"Authorization": f"Bearer {tok}"},
                              json={"messages": [{"role": "user", "content": p[-24000:]}], "max_tokens": 1800,
                                    "temperature": temperature})
            j = r.json()
            if r.status_code in (401, 403) or any(e.get("code") in (10000, 9109) for e in j.get("errors", [])):
                state.put("cfai_noperm", True)
                raise RuntimeError("Cloudflare token mein Workers AI ijaazat nahi")
            if not j.get("success"):
                last = f"{m}: {str(j.get('errors'))[:120]}"
                continue
            out = j["result"].get("response")
            if isinstance(out, (dict, list)):
                out = json.dumps(out, ensure_ascii=False)
            if not out:
                last = f"{m}: khaali jawab"
                continue
            state.put("cfai_noperm", False)
            state.put("gemini_last_model", "cloudflare " + m.split("/")[-1])
            return _json(out) if json_mode else out
        except RuntimeError:
            raise
        except Exception as e:
            last = f"{m}: {e}"
    raise RuntimeError(f"Cloudflare AI nahi chala ({last})")


def _json(txt):
    """Sochne wale (naye) model JSON ke aas-paas extra text bhi dete hain: pehla poora {...} nikaalo."""
    t = re.sub(r"^```(json)?|```$", "", txt.strip()).strip()
    try:
        return json.loads(t)
    except Exception:
        pass
    start = t.find("{")
    depth = 0
    for i in range(start, len(t)) if start >= 0 else []:
        depth += t[i] == "{"
        depth -= t[i] == "}"
        if depth == 0:
            return json.loads(t[start:i + 1])
    raise ValueError("JSON nahi mila")


def ask_gemini(prompt, json_mode=True, temperature=0.3):
    from .guard import scrub_for_ai              # v2.3.0: Gemini Blindfold (DLP) - koi secret/phone/email AI tak nahi
    prompt = scrub_for_ai(prompt)
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("Gemini key nahi")
    mod, fn = _caller()
    low = _low(mod, fn)
    ck = None
    if low:
        import hashlib as _hl
        ck = _hl.md5(f"{json_mode}|{prompt}".encode()).hexdigest()
        hit = _cache_get(ck)
        if hit is not None:
            _use(mod, fn, "cache")
            return hit
    _use(mod, fn, "call")
    last = None
    for m in _models(low):
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                              params={"key": key}, timeout=90,
                              json={"contents": [{"parts": [{"text": prompt}]}],
                                    "generationConfig": {"temperature": temperature, **(
                                        {"responseMimeType": "application/json"} if json_mode else {})}})
            j = r.json()
            if r.status_code in (429, 403) or "quota" in json.dumps(j).lower():
                _cool(m, j)
                _use(mod, fn, "quota")
                log(f"brain: {m} ki seema (thodi der), agla model")
                last = f"{m} quota"
                continue
            if r.status_code == 404:          # model band ho gaya -> aaj ke liye hatao
                _cool(m, day=True)
                last = f"{m}: model nahi mila"
                continue
            if r.status_code != 200:
                last = f"{m}: {r.status_code} {j.get('error', {}).get('message', '')[:120]}"
                state.update("gemini_status", lambda d, m=m, x=last: {**(d or {}), m: x[:80]}, {})
                continue
            cands = j.get("candidates") or []
            parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
            txt = "".join(p_.get("text", "") for p_ in parts if not p_.get("thought"))
            if not txt:                      # v2.1.0: block / khaali jawab = agla model (pehle KeyError 'candidates')
                why = (j.get("promptFeedback") or {}).get("blockReason") or (cands[0].get("finishReason") if cands else "")
                last = f"{m}: khaali jawab ({why or 'bina kaaran'})"
                state.update("gemini_status", lambda d, m=m, x=last: {**(d or {}), m: x[:80]}, {})
                continue
            state.update("gemini_status", lambda d, m=m: {**(d or {}), m: "ok"}, {})
            state.put("gemini_last_model", m)
            state.put("gemini_last_error", "")
            out_ = txt if not json_mode else _json(txt)
            if ck:
                _cache_put(ck, out_)
            return out_
        except Exception as e:
            last = f"{m}: {e}"
            state.update("gemini_status", lambda d, m=m, x=str(e): {**(d or {}), m: x[:80]}, {})
    state.put("gemini_last_error", str(last)[:300])
    try:                                     # v2.1.0: doosra dimaag (Cloudflare Workers AI)
        _use(mod, fn, "cf")
        return ask_cf(prompt, json_mode, temperature)
    except Exception as e:
        log(f"brain: cloudflare AI bhi nahi: {e}")
    raise RuntimeError(f"Gemini nahi chala ({last})")


def remember(who, text):
    state.update("chat_log", lambda l: ((l or []) + [f"{who}: {text[:600]}"])[-30:], [])


def understand(msg, facts, tool_results=""):
    from . import kb
    brands = ", ".join(f"{k}: {v['name']}" for k, v in BRANDS.items())
    dia = "; ".join(f"{r['kind']}:{r['text'][:80]}" for r in diary.recent(15))
    chat = "\n".join(state.get("chat_log", [])[-20:])
    if tool_results:
        facts = facts + "\nTOOL RESULTS (abhi nikale, inhi se jawab do, need dobara mat maango jab tak zaroori na ho):\n" + tool_results
    try:
        out = ask_gemini(PROMPT.format(brands=brands, kb=kb.text(), facts=facts[:16000], diary=dia[:2000], msg=msg[:1500],
                                       chat=chat[:5000], actions=ACTIONS, tools=kb.TOOLS), temperature=0.4)
        if not (out.get("need") and not tool_results):
            remember("Manoj", msg)
            remember("Bot", out.get("reply", ""))
        if out.get("action") not in ACTIONS:
            out["action"] = "chat"
        if out.get("brand") not in BRANDS and out.get("brand") != "all":
            out["brand"] = guess_brand(msg)
        return out
    except Exception as e:
        log(f"brain fallback: {e}")
        return {"action": "chat", "brand": guess_brand(msg), "topic": "", "time": "", "thumb": 0, "auto": None,
                "reply": _down_text(), "_down": True}


def _down_text():
    import time as _t
    cool = [v for v in (state.get("gemini_cool") or {}).values() if isinstance(v, (int, float)) and v > _t.time()]
    wait = int((min(cool) - _t.time()) / 60) + 1 if cool else 1
    extra = ("\n🔑 Doosra dimaag (Cloudflare AI) ke liye token mein 'Workers AI: Read' jodna baaki (Pending list)."
             if state.get("cfai_noperm") else "")
    return (f"🧠 Dono dimaag abhi busy (Google ki free seema). Lagbhag {wait} min mein khud wapas. Tab tak buttons, "
            "'raasta haal', 'pending', 'haal' jaise seedhe hukum chalte hain." + extra)


def guess_brand(msg):
    m = msg.lower().replace(" ", "")
    if any(w in m for w in ("sabbrand", "charon", "harchannel", "allbrand", "charobrand")):
        return "all"
    for k, v in {"sunonatak": ["suno", "natak", "kahani"], "money": ["money", "sip", "nivesh"],
                 "deals": ["deal", "labh", "offer"], "pahadi": ["pahad", "pahadi", "zameen", "jameen"]}.items():
        if any(w in m for w in v):
            return k
    return ""


def summary(intent):
    a = intent["action"]
    b = "Charon brand" if intent.get("brand") == "all" else BRANDS.get(intent.get("brand") or "", {}).get("name", "")
    return {"make_video": f"🎬 {b or '(brand?)'} ki video banana" + (f" — topic: {intent['topic']}" if intent.get("topic") else ""),
            "make_long": f"📺 {b or '(brand?)'} ki LAMBI video (8-12 min) banana" + (f" — topic: {intent['topic']}" if intent.get("topic") else ""),
            "set_schedule": f"⏰ {b or '(brand?)'} ka roz ka samay {intent.get('time') or '(samay?)'} karna",
            "set_auto": f"🤖 Auto-upload {'ON' if intent.get('auto') else 'OFF'} karna",
            "set_count": f"⬆️ Roz ki upload seema {intent.get('count') or '?'} karna",
            "platform": f"🔀 {intent.get('brand')} ka {intent.get('topic')} {'chalu' if intent.get('auto') else 'band'} karna",
            "pause": "⏸ Roz ka kaam rokna", "resume": "▶️ Roz ka kaam chalu karna",
            "approve": f"✅ Pending video Thumb {intent.get('thumb') or 1} se daalna",
            "reject": "❌ Pending video hatana", "new_thumbs": "🎨 Naye thumbnail banana",
            "add_topic": f"🧩 {b or '(brand?)'} ke liye aage ka topic yaad rakhna: {intent.get('topic') or '?'}",
            "rule": f"📌 Pakka niyam (hamesha laagu): {intent.get('topic') or '?'}",
            "set_report": f"🕗 " + {"site": "Website ki roz ki report", "day": "Din ki report", "events": "Tyohaar/events report"}
            .get(intent.get("topic"), str(intent.get("topic"))) + f" roz theek {intent.get('time')} baje (IST) bhejna"}.get(a, a)



def ask_grounded(prompt, temperature=0.1):
    """Google Search ke saath Gemini (asli, aaj ki jaankari + source links). Returns (text, [urls])."""
    import time as _t
    from .guard import scrub_for_ai              # v2.3.0: Gemini Blindfold (DLP)
    prompt = scrub_for_ai(prompt)
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("Gemini key nahi")
    if _t.time() < (state.get("grounded_off_until") or 0):   # v2.1.2: 3 din mein ~50 bekaar koshish (audit) -> ruko
        raise RuntimeError("Google-search wala Gemini thodi der band (free seema)")
    _mod, _fn = _caller()
    _use(_mod, _fn + "[google]", "call")
    gcool = state.get("grounded_cool") or {}
    last = None
    for m in [x for x in _models() if not (isinstance(gcool.get(x), (int, float)) and gcool[x] > _t.time())]:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                              params={"key": key}, timeout=120,
                              json={"contents": [{"parts": [{"text": prompt}]}], "tools": [{"google_search": {}}],
                                    "generationConfig": {"temperature": temperature}})
            j = r.json()
            if r.status_code == 429 or (r.status_code == 403 and "quota" in json.dumps(j).lower()):
                _cool(m, j, key="grounded_cool")
                last = f"{m}: quota"
                continue
            if r.status_code != 200:
                last = f"{m}: {r.status_code} {j.get('error', {}).get('message', '')[:100]}"
                continue
            c = j["candidates"][0]
            txt = "".join(p.get("text", "") for p in c["content"]["parts"])
            gm = c.get("groundingMetadata", {})
            urls = [ch.get("web", {}).get("uri", "") for ch in gm.get("groundingChunks", [])]
            titles = [ch.get("web", {}).get("title", "") for ch in gm.get("groundingChunks", [])]
            state.put("grounded_last_model", m)
            return txt, [f"{t} {u}"[:160] for t, u in zip(titles, urls) if u]
        except Exception as e:
            last = f"{m}: {e}"
    state.put("grounded_off_until", _t.time() + 3600)
    raise RuntimeError(f"Google-search wala Gemini nahi chala ({last})")

"""v3.5.0: Sab Hisaab SERVICES desk (23 Nov 2026, owner ne plan FINAL kiya).

Kya karta hai (purane kaam ko CHHUE bina - alag module, apna on/off 'services band/chalu'):
  1) Cloudflare Worker 'sabhisaab-leads' (free) - website form ka message JSON mein rakhta hai + turant Telegram.
     VM band ho tab bhi lead nahi khota.
  2) VM har 5 min worker se naye lead kheenchta hai -> data/services/leads.jsonl (append-only).
  3) Kaam pehchaan: SIRF rate list ke keyword (Gemini nahi - free tier khatam ho to bhi chalta hai).
  4) Quote: price SIRF svc_rates.json se. Guard: floor se neeche / max se upar = ruk + owner ko alert.
     Har quote ka version (SH..-v1, v2). Owner ✅ ke bina customer tak kuch nahi jaata.
  5) Audit log: har badlav hash-chain mein (pichhli line ka hash agli mein) - koi line mitaye/badle to raat ki jaanch pakad leti.
  6) Referral: REF-code; credit sirf payment ke 7 din baad; same phone = nahi; mahine mein max 5; cash nahi.
  7) Backup: har ghante data/services ki copy (72 ghante), raat ko audit + roz ki report.
  8) Demo ginti: website ke demo par kitne log aaye/ruke/click kiye (worker /ev) - roz report + 'services report'.
Niyam: owner ka naam/QR public kahin nahi; UPI QR sirf private quote mein; koi cold message nahi (sirf jisne form bhara).
"""
import datetime
import hashlib
import json
import re
import secrets
import shutil
import threading
import time

import requests

from . import state
from .config import DATA, SECRETS
from .log import log

NAME = "sabhisaab-leads"
DIR = DATA / "services"
BAK = DATA / "services_bak"
CFG = SECRETS / "svc.json"
RATES_F = __import__("pathlib").Path(__file__).with_name("svc_rates.json")
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
WA_OWNER = "919917436371"
LOCK = threading.Lock()
REF_DAYS = 7
REF_MONTH_CAP = 5
KEEP_LEAD_DAYS = 90


# ---------------------------------------------------------------- files
def _p(name):
    DIR.mkdir(parents=True, exist_ok=True)
    return DIR / name


def _cfg():
    try:
        return json.loads(CFG.read_text())
    except Exception:
        return {}


def _save_cfg(c):
    CFG.parent.mkdir(parents=True, exist_ok=True)
    CFG.write_text(json.dumps(c, indent=1))


def _read(name):
    f = _p(name)
    if not f.exists():
        return []
    out = []
    for ln in f.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(ln))
        except Exception:
            pass
    return out


def _append(name, obj):
    with LOCK:
        with open(_p(name), "a", encoding="utf-8") as f:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def now():
    return datetime.datetime.now(IST)


# ---------------------------------------------------------------- audit (hash chain)
def audit(action, **kw):
    """Har badlav ki line. h = sha256(pichhla h + ye line) - beech ki line badli to chain tootegi."""
    with LOCK:
        f = _p("audit.jsonl")
        prev = "0"
        if f.exists():
            last = f.read_text(encoding="utf-8").strip().splitlines()[-1:] or ["{}"]
            try:
                prev = json.loads(last[0]).get("h", "0")
            except Exception:
                prev = "broken"
        row = {"t": now().isoformat(timespec="seconds"), "a": action, **kw}
        row["h"] = hashlib.sha256((prev + json.dumps(row, ensure_ascii=False, sort_keys=True)).encode()).hexdigest()[:20]
        with open(f, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def audit_ok():
    prev, n = "0", 0
    for row in _read("audit.jsonl"):
        h = row.pop("h", "")
        if hashlib.sha256((prev + json.dumps(row, ensure_ascii=False, sort_keys=True)).encode()).hexdigest()[:20] != h:
            return False, n
        prev, n = h, n + 1
    return True, n


# ---------------------------------------------------------------- rates
_R = {}


def rates():
    if not _R:
        body = json.loads(RATES_F.read_text(encoding="utf-8"))
        sha = body.pop("sha", "")
        raw = json.dumps(body, ensure_ascii=False, sort_keys=True)
        if hashlib.sha256(raw.encode()).hexdigest()[:16] != sha:
            raise RuntimeError("svc_rates.json ka sha nahi milta - rate list kisi ne badli. Quote ROKE.")
        body["sha"] = sha
        _R.update(body)
        _R["by"] = {i["id"]: i for i in body["items"]}
    return _R


def _words(s):
    return set(re.findall(r"[a-z0-9ऀ-ॿ]+", (s or "").lower()))


def classify(text, picked=""):
    """-> (items[], red_name|None). Picked = form ka chuna hua kaam (sabse bharosemand)."""
    R = rates()
    w = _words(text) | _words(picked)
    low = " " + (text or "").lower() + " "
    for r in R["red"]:
        if any(k in low for k in r["kw"]):
            if not any(i["name"] == picked for i in R["items"]):
                return [], r["name"]
    if picked:
        for i in R["items"]:
            if i["name"] == picked or i["id"] == picked:
                return [i], None
    sc = []
    for i in R["items"]:
        if i.get("hide"):                                   # v3.9.2: SEBI - order lagane wale bot public quote mein nahi
            continue
        if i.get("new"):                                    # v3.9.2: naye kaam ke kw = naam ke shabd (dohri ginti nahi) -> purane khaas kaam aage
            s = len(w & set(i["kw"])) * 2
        else:
            s = len(w & set(i["kw"])) * 2 + len(w & _words(i["name"]))
        if s >= 2:
            sc.append((s, i))
    sc.sort(key=lambda x: -x[0])
    return [i for _, i in sc[:3]], None


def price(item, code="", urgent=False, care=False):
    """Discount niyam rate list se. Guard: floor <= final <= max. Galti par exception (quote nahi banta)."""
    R = rates()
    D = R["discount"]
    p = item["price"]
    off = 0
    code = (code or "").upper().strip()
    if code.startswith("REF-"):
        off += D["ref"]
    elif code in ("LABH10", "NATAK10", "MONEY10", "PAHADI10"):
        off += D["brand"]
    if care and item["cat"] != "care":
        off += D["care"]
    try:
        off += offer_pct(item.get("id", ""))           # v3.8.0: hafte ki sale / tyohar (asli date)
    except Exception as e:
        log(f"svc offer: {e}")
    off = min(off, D["max"])
    d = round(p * off / 100)
    if p < D["small_cap_under"]:
        d = min(d, D["small_cap"])
    final = p - d
    if final < item["floor"]:                       # discount se floor ke neeche - floor par roko (nuksan nahi)
        final, d = item["floor"], p - item["floor"]
    if urgent:
        final = round(final * (100 + D["urgent"]) / 100)
    if not (item["floor"] <= final <= item["max"] * 1.5):
        raise ValueError(f"GUARD: {item['id']} final {final} seema ke bahar ({item['floor']}-{item['max']})")
    adv = final if item["cat"] == "micro" else min(final, max(99, round(final * .3)))   # v3.8.0: ~30% (FAQ jaisa; pehle galti se floor tha)
    return {"base": p, "off_pct": off, "off": d, "final": final, "advance": adv, "floor": item["floor"]}


# ---------------------------------------------------------------- v3.8.0 sachchi sale + tyohar offer
SALE_PCT = 20           # hafte ka 1 kaam - max 20%, par SIRF jitna floor (nuksan-rekha) ke upar ho; asli date (Mon-Sun IST)
FEST_PCT = 5            # bade tyohar se 2 din pehle se tyohar ke din tak (floor ke upar jitna ho)
# Sach: hamare rate pehle se bazaar se 70-90% kam aur floor ke paas hain - isliye sale aksar 10% hi ho paati hai.
# Page/video par hamesha ASLI final rakam dikhti hai (sirf % nahi), taaki koi jhootha daava na ho.
SALE_POOL = ["m-biodata", "w-card", "w-1page", "w-gmb", "c-calc", "s-bill", "s-khata", "b-wa", "d-logo", "d-post30",
             "p-cv", "w-book", "w-menu", "u-email", "m-letter", "m-formula", "m-maps"]
SEASON_F = DIR / "season.json"      # season video: {date, name, item, source(sarkari link)} - bina source video NAHI


def offer(day=None):
    """-> {"sale": {...}, "fest": {...}|None}. Nakli jaldi nahi: har offer ki asli date."""
    from . import indiacal
    d = datetime.date.fromisoformat(day) if day else now().date()
    mon = d - datetime.timedelta(days=d.weekday())
    wk = int(mon.strftime("%G%V"))
    by = rates()["by"]
    def room(i):                                   # floor ke upar kitna % (5 ke kadam mein)
        x = by[i]
        return int((1 - x["floor"] / x["price"]) * 100 // 5 * 5)
    pool = [i for i in SALE_POOL if i in by and room(i) >= 10] or [i for i in by if room(i) >= 10]
    sid = pool[wk % len(pool)]
    out = {"sale": {"item": sid, "name": by[sid]["name"], "pct": min(SALE_PCT, room(sid)), "price": by[sid]["price"],
                    "now": by[sid]["price"] - round(by[sid]["price"] * min(SALE_PCT, room(sid)) / 100), "start": mon.isoformat(),
                    "end": (mon + datetime.timedelta(days=6)).isoformat()}, "fest": None}
    for k in range(0, 3):
        fd = (d + datetime.timedelta(days=k)).isoformat()
        for e in indiacal.events(fd):
            if e.get("major") and e.get("community") in ("rashtriya", "hindu", "isai", "uttarakhand", "sikh", "muslim", "jain"):
                out["fest"] = {"name": e["name_en"], "name_hi": e["name_hi"], "pct": FEST_PCT,
                               "start": (datetime.date.fromisoformat(fd) - datetime.timedelta(days=2)).isoformat(), "end": fd}
                return out
    return out


def offer_pct(item_id, day=None):
    o = offer(day)
    p = 0
    if o["sale"]["item"] == item_id:
        p += o["sale"]["pct"]
    if o["fest"]:
        p += o["fest"]["pct"]
    return p


def season_list():
    try:
        return json.loads(SEASON_F.read_text(encoding="utf-8"))
    except Exception:
        return []


def season_due(days_before=7, day=None):
    """Aaj se 'days_before' din baad wali last date (sirf sarkari source wali entry)."""
    d = datetime.date.fromisoformat(day) if day else now().date()
    want = (d + datetime.timedelta(days=days_before)).isoformat()
    return [x for x in season_list() if x.get("date") == want and str(x.get("source", "")).startswith("https://")
            and re.search(r"\.(gov|nic)\.in(/|$)", x["source"]) and x.get("item") in rates()["by"]]


# ---------------------------------------------------------------- leads
def _clean_phone(s):
    d = re.sub(r"\D", "", s or "")
    if len(d) == 10:
        d = "91" + d
    return d


def leads():
    return {x["id"]: x for x in _read("leads.jsonl") if x.get("id")}


def lead_state(lid):
    st = {}
    for e in _read("events.jsonl"):
        if e.get("id") == lid:
            st.update(e)
    return st


def _event(lid, **kw):
    _append("events.jsonl", {"id": lid, "t": now().isoformat(timespec="seconds"), **kw})
    audit("event", id=lid, **kw)
    if kw.get("status"):
        _bahi(lid, kw["status"], **{k: v for k, v in kw.items() if k in ("paid", "amt", "final")})


# ---------------- v3.8.7: BAHI-KHATA - zindagi bhar ka kaam ka record (owner: "record life time, kabhi delete nahi") ----------------
# Har kaam ki har ghatna ek line: id, tarikh, kaam, kahan se aaya, stage, rakam. Kabhi mitaya/badla nahi jaata (sirf jodta hai),
# saal-bhar wale backup mein bhi poora. Privacy: naam/phone/sandesh/IP kabhi nahi - sirf phone ke aakhri 4 ank (privacy page jaisa).
def _bahi(lid, what, **kw):
    try:
        L = leads().get(lid) or {}
        row = {"t": now().isoformat(timespec="seconds"), "id": lid, "e": what}
        if what == "lead":
            row.update(kaam=(L.get("service") or "")[:80], src=(L.get("src") or "")[:40], l4=str(L.get("phone") or "")[-4:])
        if what == "paid":
            row.update(l4=str(L.get("phone") or "")[-4:])
        row.update({k: v for k, v in kw.items() if v not in (None, "")})
        _append("bahi.jsonl", row)
    except Exception as e:
        log(f"svc bahi: {e}")


def bahi_text(q=""):
    rows = _read("bahi.jsonl")
    q = (q or "").strip().upper()
    if q:
        rows = [r for r in rows if r.get("id") == q or (q.isdigit() and len(q) == 4 and r.get("l4") == q)]
        ids = {r["id"] for r in rows}
        rows = [r for r in _read("bahi.jsonl") if r.get("id") in ids]
    if not rows:
        return "📒 Bahi mein kuch nahi mila." + (" (SH... number ya mobile ke aakhri 4 ank likhiye)" if q else "")
    paid = sum(int(r.get("paid") or 0) for r in rows if r.get("e") == "paid") - sum(int(r.get("amt") or 0) for r in rows if r.get("e") == "refund")
    kaam = len({r["id"] for r in rows if r.get("e") in ("lead", "manual")})
    head = f"📒 Bahi-khata{' — ' + q if q else ' (zindagi bhar)'}: {kaam} kaam · kul mila ₹{paid}\n"
    lines = []
    for r in rows[-25:]:
        x = " ".join(f"{k}={v}" for k, v in r.items() if k not in ("t", "id", "e"))
        lines.append(f"{r['t'][:10]} {r['id']} {r['e']} {x}"[:150])
    return head + "\n".join(lines)


def ingest(raw):
    """Ek naya lead (worker se). Dohra id = chhod. Quote draft + owner ko button."""
    lid = raw.get("id")
    if not lid or lid in leads():
        return None
    if raw.get("name") == "Bot jaanch" and str(raw.get("phone", "")).endswith("9999999999"):
        return None                                   # form ki apne aap jaanch - asli kaam nahi
    raw["phone"] = _clean_phone(raw.get("phone"))
    try:                                              # v3.9.3 (chat 24 Nov: 'Abhi chahiye' 5 card 1 min mein): wahi number + wahi
        t0 = datetime.datetime.fromisoformat(str(raw.get("t") or now().isoformat())[:19])     # likhawat 30 min mein = ek hi kaam
        for oid, o in list(leads().items())[-40:]:
            if (o.get("phone") == raw["phone"] and raw["phone"] and (o.get("message") or "").strip() == (raw.get("message") or "").strip()
                    and abs((t0 - datetime.datetime.fromisoformat(str(o.get("t"))[:19])).total_seconds()) < 1800):
                audit("lead_dup", id=lid, same=oid)
                return None
    except Exception as e:
        log(f"svc dedupe: {e}")
    _append("leads.jsonl", raw)
    audit("lead", id=lid, src=raw.get("src", ""), code=raw.get("code", ""))
    _bahi(lid, "manual" if str(raw.get("src", "")).startswith("manual") else "lead")
    return draft(lid)


def manual_add(name, phone, message, how="call"):
    """v3.8.7: phone/WhatsApp/dukaan par aaya kaam - website jaisa hi CRM + customer ka gupt page + bahi. Lautata hai lead id."""
    import secrets
    ph = _clean_phone(phone)
    if not re.fullmatch(r"91[6-9]\d{9}", ph):
        raise ValueError("mobile 10 ank ka chahiye (6/7/8/9 se shuru)")
    t = now()
    lid = "SH" + t.strftime("%y%m%d") + secrets.token_hex(2).upper()
    while lid in leads():
        lid = "SH" + t.strftime("%y%m%d") + secrets.token_hex(2).upper()
    raw = {"id": lid, "k": secrets.token_urlsafe(12)[:16], "ref": "REF-" + lid[-4:], "t": t.isoformat(), "name": name[:80], "phone": ph,
           "message": message[:3000], "service": "", "code": "", "src": f"manual-{how}", "page": "manual", "ip": ""}
    c = _cfg()
    try:
        if c.get("url"):
            requests.post(f"{c['url']}/{c['key']}/add", json=raw, timeout=(8, 20)).raise_for_status()
    except Exception as e:
        log(f"svc manual add {lid}: {e}")
        _append("push_queue.jsonl", {"id": lid, "add": raw, "patch": {}, "t": t.isoformat(timespec="seconds")})
    ingest(raw)
    if how == "wa":                             # v3.9.8: WhatsApp wala pakka hua -> website ka sabse purana 'WhatsApp dabaya' yaad hata do
        try:
            from . import leadbox as _LBw
            _w = _LBw.wa_leads(7)
            if _w:
                state.update("lb_done", lambda L: ((L or []) + [str(_w[0]["id"])])[-500:], [])
        except Exception as e:
            log(f"manual wa done: {e}")
    return lid


SITE = "https://sabhisaab.com"
def _B():
    """v3.9.5: referral bonus ke niyam EK srot se (app/bonus.py) - neeche ke REF_* sirf purane naam (default) hain."""
    from . import bonus
    return bonus.R()


REF_PCT = 10            # v3.8.0: dost ke PAID bill ka 10% (fixed ₹50/₹100 nahi - ₹10 resume par nuksan nahi)
REF_MIN_BILL = 300      # isse chhote bill par bonus nahi banta
REF_MAX = 500           # ek bonus max
REF_USE_PCT = 10        # bonus agle PAID bill ka max 10% kaat sakta hai (kaam kabhi free nahi)
REF_EXPIRY_DAYS = 90    # = data mitane ke 90 din


def _kb(rows):
    """Telegram buttons: (text, 'sv:..') = callback, (text, 'https://..') = link."""
    return {"inline_keyboard": [[({"text": t, "url": d} if d.startswith("http") else {"text": t, "callback_data": d[:64]})
                                 for t, d in row] for row in rows]}


def page_link(lid):
    L = leads().get(lid) or {}
    return f"{SITE}/q?id={lid}&k={L.get('k', '')}" if L.get("k") else ""


def _wa(phone, msg):
    from urllib.parse import quote
    return f"https://wa.me/{phone}?text={quote(msg)}"


def _push(lid, **patch):
    """Worker (customer ka page) ko naya haal. Fail ho to queue - agle sync mein dobara."""
    c = _cfg()
    if not c.get("url"):
        _append("push_queue.jsonl", {"id": lid, "patch": patch, "t": now().isoformat(timespec="seconds")})
        return False
    try:
        r = requests.post(f"{c['url']}/{c['key']}/set", json={"id": lid, "patch": patch}, timeout=(8, 20))
        r.raise_for_status()
        return True
    except Exception as e:
        log(f"svc push {lid}: {e}")
        _append("push_queue.jsonl", {"id": lid, "patch": patch, "t": now().isoformat(timespec="seconds")})
        return False


def _flush_push():
    rows = _read("push_queue.jsonl")
    if not rows or not _cfg().get("url"):
        return 0
    with LOCK:
        _p("push_queue.jsonl").write_text("", encoding="utf-8")
    ok = 0
    for r in rows:
        if r.get("add"):
            try:
                requests.post(f"{_cfg()['url']}/{_cfg()['key']}/add", json=r["add"], timeout=(8, 20)).raise_for_status()
                ok += 1
            except Exception:
                _append("push_queue.jsonl", r)
            continue
        ok += 1 if _push(r["id"], **r["patch"]) else 0
    return ok


def credits_for(phone):
    """Is phone ke paas kitna referral bonus (given, expire nahi, use nahi)."""
    tot, rows = 0, []
    lim = (now() - datetime.timedelta(days=_B()["ref_expiry_days"])).isoformat()
    by_id = leads()
    for r in _read("referral.jsonl"):
        to = by_id.get(r.get("to")) or {}
        if to.get("phone") == phone and r.get("status") == "given" and r.get("given_at", r.get("due", "")) >= lim:
            tot += r["credit"]
            rows.append(r)
    return tot, rows


def draft(lid, override=None, note=""):
    from . import tg
    L = leads().get(lid)
    if not L:
        return tg.say(f"❓ {lid} nahi mila")
    items, red = classify(L.get("message", ""), L.get("service", ""))
    ver = int(lead_state(lid).get("ver") or 0) + 1
    link = page_link(lid)
    hello = _wa(L["phone"], f"Namaste {L.get('name', '')} ji 🙏 Sab Hisaab se. Aapka kaam mila ({lid}). "
                            f"Thoda samajhna tha - abhi baat kar sakte hain?" + (f"\nAapka page: {link}" if link else ""))
    head = (f"🛎 KAAM {lid}-v{ver}{' ⚡URGENT' if L.get('urgent') else ''}\n👤 {L.get('name')}  📞 +{L.get('phone')}\n"
            f"💬 {L.get('message', '')[:600]}\n" + "".join(f"• {k}: {v[:200]}\n" for k, v in (L.get("fields") or {}).items()) + f"🏷 Code: {L.get('code') or '-'} | Budget: {L.get('budget') or '-'} | Src: {L.get('src') or '-'}")
    talk = [("💬 WhatsApp", hello), ("📞 Uthaya", f"sv:cu:{lid}"), ("📵 Nahi", f"sv:cn:{lid}"), ("⏰ Baad", f"sv:cb:{lid}")]
    if red:
        _event(lid, ver=ver, status="red", red=red)
        return tg.say(head + f"\n\n🔴 Ye kaam NAHI lena: {red}\nCustomer ko vinamra mana + sahi vikalp:",
                      _kb([[("📝 Mana ka message", f"sv:no:{lid}")]]))
    if not items and override is None:
        _event(lid, ver=ver, status="manual")
        return tg.say(head + "\n\n🟡 Rate list mein seedha nahi mila (custom). Pehle baat karke kaam samjhein, phir likhein:\n"
                      f"quote {lid} 499 <kaam ka naam>", _kb([talk]))
    it = items[0] if items else {"id": "custom", "cat": "custom", "name": note or "Custom kaam",
                                 "price": override, "floor": max(10, int(override * .6)), "max": override * 2}
    if override is not None:
        it = dict(it, price=int(override), name=note or it["name"])
        it["floor"] = min(it["floor"], it["price"]) if it["id"] != "custom" else it["floor"]
    try:
        q = price(it, L.get("code"), L.get("urgent"), L.get("care"))
    except Exception as e:
        _event(lid, ver=ver, status="guard", err=str(e))
        return tg.say(head + f"\n\n⛔ {e}\nQuote ROKA. Sahi price: quote {lid} <rupaye>")
    cr, _ = credits_for(L["phone"])
    use = max(0, min(cr, round(q["final"] * _B()["ref_use_pct"] / 100), q["final"] - it["floor"])) if cr else 0
    if use:
        q["final"] -= use
        q["credit_use"] = use
        q["advance"] = min(q["advance"], q["final"])
    q.update({"item": it["id"], "name": it["name"], "days": it.get("days", "baat karke"), "risk": it.get("risk", "G"), "rev": _revisions_ok(it["id"]),
              "valid": (now() + datetime.timedelta(days=7)).strftime("%Y-%m-%d"), "market": it.get("market")})
    _event(lid, ver=ver, status="draft", quote=q)
    alt = "\n".join(f"   • {i['name']} ₹{i['price']}" for i in items[1:]) if len(items) > 1 else ""
    risk = "\n🟡 Sharton wala kaam: client ka apna account/server, tip-signal nahi." if q["risk"] == "Y" else ""
    txt = (head + f"\n\n🧾 {q['name']}\n₹{q['base']}" + (f" − ₹{q['off']} ({q['off_pct']}%)" if q["off"] else "") +
           (f" − ₹{use} bonus" if use else "") +
           f"{' +50% urgent' if L.get('urgent') else ''} = ₹{q['final']}\nAdvance: ₹{q['advance']} · {q['days']}" + risk +
           (f"\nDoosre mel:\n{alt}" if alt else "") +
           "\n\n👉 Pehle baat karke kaam samjhein. Rate badalna ho: quote " + lid + " <rupaye> <naam>")
    return tg.say(txt, _kb([talk, [(f"✅ ₹{q['final']} customer ke page par bhejo", f"sv:ok:{lid}"), ("❌ Mana", f"sv:no:{lid}")]]))


def _revisions_ok(item_id):
    """'2 badlav' sirf banane wale kaam mein (resume, design, website...) - form/mobile madad mein nahi."""
    it = (rates().get("by") or {}).get(item_id) or {}
    if it.get("cat") in ("setup", "fix", "care", "guide"):
        return False
    try:
        from .svcvideo import KAAM
        if KAAM.get(item_id, ("", ""))[1] in ("मदद", "मोबाइल-कंप्यूटर"):
            return False
    except Exception:
        pass
    return True


def customer_msg(lid):
    """v3.8.8: saaf message - 'pehle ₹855' (jo advance tha) se log ulajhte the; ab kul, shuru mein, baaki alag-alag."""
    L = leads()[lid]
    st = lead_state(lid)
    q = st.get("quote") or {}
    fin, adv = int(q.get("final") or 0), int(q.get("advance") or 0)
    try:
        valid = datetime.date.fromisoformat(q.get("valid")).strftime("%d-%m-%Y")
    except Exception:
        valid = q.get("valid") or "7 din"
    mk = q.get("market")
    try:
        mk = int(min(mk)) if isinstance(mk, (list, tuple)) else int(mk or 0)
    except Exception:
        mk = 0
    lines = [f"Namaste {L.get('name', '')} ji 🙏",
             f"Sab Hisaab — aapka kaam number: {lid}",
             f"Kaam: {q.get('name')}",
             f"Kul rate: ₹{fin:,}" + (f" (bazaar mein aam taur par ₹{int(mk):,}+)" if mk and int(mk) > fin else "")
             + (f" · ₹{q['credit_use']} bonus kata" if q.get("credit_use") else "")]
    if 0 < adv < fin:
        lines.append(f"Shuru mein (advance): ₹{adv:,} · Baaki ₹{fin - adv:,} kaam poora hone par")
    else:
        lines.append(f"Payment: ₹{fin:,} kaam shuru karne se pehle")
    lines.append(f"Samay: {q.get('days')}" + (" · 2 badlav shaamil" if _revisions_ok(q.get("item")) else ""))
    lines += ["", "👉 Rate theek lage to is page par 'Haan' dabaiye — wahin payment ka QR khulega:", page_link(lid),
              "Isi page par apne kaam ki details/photo bhej sakte hain aur kaam ka haal dekh sakte hain.", "",
              f"Ye rate {valid} tak.",
              f"Dost ko code {L.get('ref', '')} dijiye — unhe 10% tak chhoot, aapko unke bill ka 10% bonus (₹300+ ke bill par, agle kaam mein).",
              "Koi sawal ho to isi WhatsApp par likhiye 🙏"]
    return "\n".join(lines)


def wa_link(lid):
    return _wa(leads()[lid]["phone"], customer_msg(lid))


def send_rate(lid, by="owner"):
    """Ek click: quote -> customer ka page (Haan dabate hi QR). WhatsApp message bhara hua owner ko."""
    st = lead_state(lid)
    q = st.get("quote")
    if st.get("status") != "draft" or not q:
        return f"⛔ {lid}: abhi '{st.get('status')}' - pehle quote banayein (quote {lid} <rupaye>)."
    c = _cfg()
    patch = {"quote": {k: q.get(k) for k in ("name", "final", "advance", "days", "base", "off", "valid", "note")},
             "status": "rate", "pay_amt": q.get("advance") or q.get("final"), "item": q.get("item", "")}
    if c.get("upi"):
        patch["upi"] = c["upi"]
    pushed = _push(lid, **patch)
    _event(lid, status="rate", by=by)
    warn = "" if c.get("upi") else "\n⚠️ UPI ID set nahi - QR nahi dikhega. Likhein: services upi <aapki-upi@bank>"
    return (f"📤 {lid}: ₹{q['final']} customer ke page par {'chala gaya ✅' if pushed else 'queue mein (5 min mein)'}.{warn}\n"
            f"Customer ko batane ke liye tap (message bhara hua):\n{wa_link(lid)}")


def files_delete(lid):
    """v3.8.1: kaam ke baad customer ke documents worker se mitao (privacy: 'hum document kaam ke baad nahi rakhte')."""
    c = _cfg()
    if not c.get("url"):
        return 0
    try:
        r = requests.post(f"{c['url']}/{c['key']}/fdel", json={"id": lid}, timeout=(8, 30))
        n = (r.json() or {}).get("n", 0)
        if n:
            audit("files_deleted", id=lid, n=n)
            from . import tg
            tg.say(f"🗑 {lid}: customer ki {n} file server se mita di. Telegram chat mein aayi copy bhi kaam ke baad mita dijiye.")
        return n
    except Exception as e:
        log(f"svc fdel {lid}: {e}")
        return 0


def set_stage(lid, stage, **extra):
    """Owner override - koi bhi stage. Log + page par."""
    _event(lid, status=stage, by="owner", **extra)
    _push(lid, status=stage, **{k: v for k, v in extra.items() if k in ("paid", "due", "deliver_note", "pay_amt", "upi")})
    return f"✔ {lid} → {stage}" + (f" {extra}" if extra else "")


def mark_paid(lid, amt):
    L = leads().get(lid)
    if not L:
        return f"❓ {lid} nahi mila"
    amt = int(amt)
    _append("payments.jsonl", {"id": lid, "amt": amt, "t": now().isoformat(timespec="seconds")})
    tot = sum(p_["amt"] for p_ in _read("payments.jsonl") if p_["id"] == lid)
    q = lead_state(lid).get("quote") or {}
    stage = "working" if tot >= (q.get("advance") or 0) else "accepted"
    _event(lid, status="paid", paid=amt)
    _event(lid, status=stage)
    rest = max(0, (q.get("final") or 0) - tot)
    _push(lid, status=stage, paid=tot, pay_amt=rest or 0)
    if q.get("credit_use"):                              # bonus istemaal hua - band karo
        used, need = [], q["credit_use"]
        rows = _read("referral.jsonl")
        for r in rows:
            if need <= 0:
                break
            to = leads().get(r.get("to")) or {}
            if to.get("phone") == L["phone"] and r.get("status") == "given":
                if r["credit"] > need:                   # v3.9.5: aadha istemaal - baaki bonus customer ke paas rahe (pehle poora 'used' ho jaata tha)
                    rows.append({**r, "credit": need, "status": "used", "used_on": lid, "split_of": r.get("from")})
                    r["credit"] -= need
                    used.append(need)
                    need = 0
                    break
                r["status"] = "used"
                r["used_on"] = lid
                need -= r["credit"]
                used.append(r["credit"])
        with LOCK:
            _p("referral.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        audit("ref_used", id=lid, amt=q["credit_use"])
    code = (L.get("code") or "").upper()
    msg = f"✅ {lid}: ₹{amt} mila (kul ₹{tot}, baaki ₹{rest}). Stage: {stage}."
    try:                                                 # v3.8.7: customer ko rasid (sirf aapke tap se WhatsApp)
        rc = (f"🧾 Rasid — Sab Hisaab\nKaam: {lid} ({q.get('name') or L.get('service') or 'digital kaam'})\nAaj mila: ₹{amt}\n"
              f"Kul mila: ₹{tot}" + (f" · Baaki: ₹{rest}" if rest else " · Poora ho gaya ✔") + f"\nTareekh: {now():%d-%m-%Y}\n"
              f"Haal aur file: {page_link(lid)}\nDhanyavaad 🙏")
        msg += f"\n🧾 Rasid bhejein (tap = WhatsApp): {_wa(L['phone'], rc)}"
    except Exception as e:
        log(f"svc rasid: {e}")
    if code.startswith("REF-"):
        msg += "\n" + _ref_pending(lid, code, amt)
    return msg


def mark_refund(lid, amt):
    """Refund: ledger mein minus + is order se bana referral bonus (intezaar wala) RADD."""
    _bahi(lid, "refund", amt=int(amt))
    if lid not in leads():
        return f"❓ {lid} nahi mila"
    amt = int(amt)
    _append("payments.jsonl", {"id": lid, "amt": -amt, "t": now().isoformat(timespec="seconds"), "refund": True})
    _event(lid, status="refunded", refund=amt)
    _push(lid, status="lost")
    rows = _read("referral.jsonl")
    n = 0
    for r in rows:
        if r.get("from") == lid and r.get("status") in ("wait", "given"):
            r["status"] = "cancelled"
            n += 1
    if n:
        with LOCK:
            _p("referral.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        audit("ref_cancel", frm=lid, n=n)
    return f"↩️ {lid}: ₹{amt} refund ledger mein." + (f" Referral bonus radd ({n})." if n else "")


def _ref_owner(code):
    for x in leads().values():
        if (x.get("ref") or "").upper() == code:
            return x
    return None


def ref_credit(amt):
    """10% of PAID amount; ₹300 se chhote bill par 0; max ₹500."""
    amt = int(amt)
    b = _B()
    return 0 if amt < b["ref_min_bill"] else min(b["ref_max"], round(amt * b["ref_pct"] / 100))


def _ref_pending(lid, code, amt):
    src = _ref_owner(code)
    L = leads()[lid]
    if not src:
        return "🎟 Referral code ka maalik nahi mila - bonus nahi."
    if src["phone"] == L["phone"] or (src.get("ip") and src.get("ip") == L.get("ip")):
        audit("ref_block", id=lid, code=code, why="same phone/ip")
        return "🚫 Referral: same phone/IP - bonus NAHI (fraud niyam)."
    b = _B()
    paid = sum(p_["amt"] for p_ in _read("payments.jsonl") if p_["id"] == lid)
    credit = ref_credit(paid)
    rows = _read("referral.jsonl")
    mine = [r for r in rows if r.get("from") == lid and not r.get("split_of")]
    if mine:                                          # v3.9.5: advance par bana bonus - baaki payment aane par poore bill ka (pehle sirf advance ka 10%)
        r0 = mine[0]
        if r0.get("status") == "wait" and credit > int(r0.get("credit") or 0):
            r0["credit"] = credit
            with LOCK:
                _p("referral.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
            audit("ref_update", to=r0.get("to"), frm=lid, credit=credit)
            _push_bonus(r0.get("to"))
            return f"🎟 Referral: bonus ab poore chukaye bill (₹{paid}) par - ₹{credit}."
        return "🎟 Is order ka bonus pehle hi bana hua hai."
    mon = now().strftime("%Y-%m")
    given = [r for r in rows if r.get("to") == src["id"] and r.get("t", "").startswith(mon) and not r.get("split_of")]
    if len(given) >= b["ref_month_cap"]:
        return f"🚫 Referral: {src['id']} is mahine {b['ref_month_cap']} bonus le chuka."
    if not credit:
        return f"🎟 Referral: abhi tak chukaya ₹{paid} (₹{b['ref_min_bill']} se kam) - bonus abhi nahi banta (baaki payment par phir jaanch)."
    due = (now() + datetime.timedelta(days=b["ref_wait_days"])).isoformat(timespec="seconds")
    _append("referral.jsonl", {"to": src["id"], "from": lid, "credit": credit, "due": due, "status": "wait",
                               "t": now().isoformat(timespec="seconds"), "code": code})
    audit("ref_wait", to=src["id"], frm=lid, credit=credit)
    _push_bonus(src["id"])
    return (f"🎟 Referral: {src['name']} ko ₹{credit} bonus {b['ref_wait_days']} din baad (refund na ho to); "
            f"agle paid kaam ke bill ka max {b['ref_use_pct']}% katega, {b['ref_expiry_days']} din tak.")


def _push_bonus(lid):
    """v3.9.5: code wale ke gupt page par uska bonus (chalu / intezaar / kab tak) - customer khud dekh sake."""
    if not lid:
        return False
    try:
        from . import bonus
        bl = bonus.balance(lid)
        return _push(lid, bonus={"amt": bl["amt"], "wait": bl["wait"], "till": bl["till"]})
    except Exception as e:
        log(f"svc bonus push {lid}: {e}")
        return False


# ---------------------------------------------------------------- Cloudflare worker
JS = __import__("pathlib").Path(__file__).with_name("svc_worker.js").read_text(encoding="utf-8")

# v3.8.0: sabhisaab.com/api/* -> worker (same-origin; kuch ISP/phone workers.dev rok dete hain, isliye form atakta tha)
FN_JS = """// v3.8.0 bot ne banaya - GitHub par nahi (.gitignore). sabhisaab.com/api/* -> services worker
const W = '%s', PK = '%s';
export async function onRequest(ctx) {
  const r = ctx.request, u = new URL(r.url);
  const h = new Headers({'content-type': r.headers.get('content-type') || 'application/json', 'origin': 'https://sabhisaab.com',
    'x-sh-pk': PK, 'x-sh-ip': r.headers.get('cf-connecting-ip') || ''});
  const init = {method: r.method, headers: h};
  if (!['GET', 'HEAD'].includes(r.method)) init.body = await r.text();
  try {
    const res = await fetch(W + u.pathname + u.search, init);
    return new Response(res.body, {status: res.status, headers: {'content-type': 'application/json', 'cache-control': 'no-store'}});
  } catch (e) {
    return new Response(JSON.stringify({error: 'server se jawab nahi - dobara koshish'}), {status: 502, headers: {'content-type': 'application/json'}});
  }
}
"""



def deploy():
    """Worker banao/naya karo (dobara chalana surakshit) + website ko pata do (svc-cfg.js) + deploy."""
    from . import tg, relay, website
    tok, acc = relay._creds()
    c = _cfg()
    c.setdefault("key", secrets.token_urlsafe(24))
    if not c.get("kv"):
        found = None
        for ns in relay._api("GET", f"/accounts/{acc}/storage/kv/namespaces", tok, params={"per_page": 100}) or []:
            if ns.get("title") == NAME:
                found = ns["id"]
        c["kv"] = found or relay._api("POST", f"/accounts/{acc}/storage/kv/namespaces", tok, json={"title": NAME})["id"]
    sub = relay._subdomain(tok, acc)
    meta = {"main_module": "worker.js", "compatibility_date": "2024-09-23", "bindings": [
        {"type": "secret_text", "name": "KEY", "text": c["key"]},
        {"type": "secret_text", "name": "TG_TOKEN", "text": tg._tok()},
        {"type": "plain_text", "name": "TG_CHAT", "text": str(tg._chat())},
        {"type": "secret_text", "name": "PK", "text": c.setdefault("pk", secrets.token_urlsafe(24))},
        {"type": "kv_namespace", "name": "KV", "namespace_id": c["kv"]}]}
    meta_ai = dict(meta, bindings=meta["bindings"] + [{"type": "ai", "name": "AI"}])    # v3.8.1: sahayak (Workers AI, free seema)
    try:
        relay._api("PUT", f"/accounts/{acc}/workers/scripts/{NAME}", tok,
                   files={"metadata": (None, json.dumps(meta_ai), "application/json"),
                          "worker.js": ("worker.js", JS.encode(), "application/javascript+module")})
    except Exception as e:                                   # AI binding na mile to bina AI (FAQ sahayak phir bhi chalega)
        log(f"svc worker AI binding: {e}")
        relay._api("PUT", f"/accounts/{acc}/workers/scripts/{NAME}", tok,
                   files={"metadata": (None, json.dumps(meta), "application/json"),
                          "worker.js": ("worker.js", JS.encode(), "application/javascript+module")})
    try:
        relay._api("POST", f"/accounts/{acc}/workers/scripts/{NAME}/subdomain", tok, json={"enabled": True})
    except Exception as e:
        log(f"svc workers.dev: {e}")
    c["url"] = f"https://{NAME}.{sub}.workers.dev"
    c["made"] = time.time()
    _save_cfg(c)
    audit("deploy", url=c["url"])
    if _write_site_files(c):
        state.put("site_undeployed", True)
        threading.Thread(target=lambda: tg.say("🌐 " + str(website.deploy())), daemon=True).start()
    def _later():
        time.sleep(360)
        tg.say("🧪 Form jaanch (deploy ke baad):\n" + selftest())
    threading.Thread(target=_later, daemon=True).start()
    return f"✅ Services desk chalu: {c['url']}\nForm ka message ab JSON mein + Telegram. Website deploy ho raha hai. 6 min baad form ki jaanch aayegi."


# v3.9.8 (owner 1 Dec: 'website ke service page se kisi ne WhatsApp kiya to Leads mein dikhe, yaad rahe'): har services page par
# hamare number wale wa.me link ka click -> /api/wa (sirf page + kaam ka naam; customer ka number WhatsApp par hi aata hai).
WA_TRACK_JS = (
    "document.addEventListener('click',function(e){try{var a=e.target.closest&&e.target.closest('a[href*=\"wa.me/\"]');"
    "if(!a)return;var h=a.href||'';if(!/wa\\.me\\/\\d{8,}/.test(h))return;var q=h.split('text=')[1]||'';"
    "var t='';try{t=decodeURIComponent(q.split('&')[0]).slice(0,300)}catch(x){}"
    "var it=(a.closest('[data-item],[data-name],.svc-item,li,tr')||{});it=(it.getAttribute&&(it.getAttribute('data-name')||it.getAttribute('data-item')))||'';"
    "var b=JSON.stringify({p:location.pathname,t:t,i:it,s:(document.referrer||'').slice(0,100)+' '+location.search});"
    "var u=(window.SVC_API||'/api')+'/wa';if(navigator.sendBeacon){navigator.sendBeacon(u,new Blob([b],{type:'text/plain'}))}"
    "else{fetch(u,{method:'POST',body:b,keepalive:true})}}catch(x){}},true);\n")


def _safe_wa_sync():
    try:
        return wa_sync()
    except Exception as e:                     # purana worker (wapull nahi) = 404 -> chup, worker naya hote hi chalega
        log(f"svc wa_sync: {str(e)[:100]}")
        return 0


def wa_sync():
    """v3.9.8: worker se WhatsApp-click laao -> wa_clicks.jsonl (Leads mein 'WhatsApp dabaya')."""
    if not _cfg().get("url") or state.get("svc_off"):
        return 0
    j = _api_get("wapull", after=state.get("svc_wa_after") or "wa:0") or {}
    have = {x.get("id") for x in _read("wa_clicks.jsonl")}
    n = 0
    for w in j.get("wa", []):
        if w.get("id") and w["id"] not in have:
            _append("wa_clicks.jsonl", w)
            n += 1
    if j.get("last"):
        state.put("svc_wa_after", j["last"])
    return n


def _site_files(c):
    """v3.8.0: website ko pata - (1) svc-cfg.js: pehle same-origin /api, atke to seedha worker;
    (2) functions/api/[[path]].js (Pages Function, gupt PK ke saath - GitHub par NAHI jaata)."""
    cfg = (f"window.SVC_API='/api';window.SVC_API2='{c['url']}';window.SVC_WA='{WA_OWNER}';window.SVC_TG='{c.get('tg', '')}';"
           f"window.SVC_UPI_ON={1 if c.get('upi') else 0};\n" + WA_TRACK_JS)
    q = (__import__("pathlib").Path(__file__).parent / "assets" / "svc" / "q.html").read_text(encoding="utf-8")
    from . import bonus as _BN                            # v3.9.5: bonus ke niyam ek srot se (gupt page + svc-offer.js)
    q = q.replace("__BONUS_PAGE__", __import__("html").escape(_BN.page_text(), quote=False)).replace(
        "__FRIEND_PCT__", str(_BN.disc()["friend_pct"]))
    try:
        o = offer()
    except Exception:
        o = {}
    from . import svc_intake
    # v3.8.1: gupt page ab Pages Function (functions/q.js) se - site/ mein .html nahi, isliye website audit/SEO jaanch se alag
    # (v3.8.0 mein site/q.html tha - ZIP ke 'git pull' ne audit patch hata diya aur deploy ruka).
    fn_q = ("// v3.8.1 bot ne banaya - customer ka gupt page /q (noindex, no-store)\nconst HTML = " + json.dumps(q, ensure_ascii=False) +
            ";\nexport async function onRequest() {\n  return new Response(HTML, {headers: {'content-type': 'text/html; charset=utf-8', "
            "'x-robots-tag': 'noindex, nofollow', 'cache-control': 'no-store', 'referrer-policy': 'no-referrer'}});\n}\n")
    return {"site/svc-cfg.js": cfg, "functions/api/[[path]].js": FN_JS % (c["url"], c.get("pk", "")), "functions/q.js": fn_q,
            "site/svc-offer.js": "window.SVC_OFFER=" + json.dumps(o, ensure_ascii=False) + ";\n" + _BN.js(), "site/svc-intake.js": svc_intake.js(),
            "site/svc-kit.js": (__import__("pathlib").Path(__file__).parent / "assets" / "svc" / "svc-kit.js").read_text(encoding="utf-8")}


def _write_site_files(c):
    """Badla ho to likho. True = kuch badla (deploy chahiye)."""
    from . import website
    if not (website.DIR / "site").exists() or not c.get("url"):
        return False
    gi = website.DIR / ".gitignore"
    try:
        g = gi.read_text() if gi.exists() else ""
        if "functions/" not in g:
            gi.write_text(g.rstrip("\n") + "\n# v3.8.0 services proxy (gupt key) - GitHub par nahi\nfunctions/\n")
    except Exception as e:
        log(f"svc gitignore: {e}")
    changed = False
    old_q = website.DIR / "site" / "q.html"                 # v3.8.0 wali file hatao (ab function se)
    if old_q.exists():
        old_q.unlink()
        changed = True
    for rel, body in _site_files(c).items():
        f = website.DIR / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        if not f.exists() or f.read_text() != body:
            f.write_text(body)
            changed = True
    try:                                                  # v3.9.5: terms + rate list ki referral line bhi wahi niyam (ek srot)
        from . import bonus as _BN
        if _BN.sync_site(website.DIR / "site"):
            changed = True
    except Exception as e:
        log(f"svc bonus sync: {e}")
    return changed


def selftest():
    """v3.8.2: form ka asli raasta jaancho (website /api aur seedha worker) - test lead save NAHI hota, Telegram nahi jaata."""
    c = _cfg()
    if not c.get("url"):
        return "❓ Services worker abhi nahi bana ('services chalu')."
    body = {"name": "Bot jaanch", "phone": "9999999999", "message": "form ki apne aap jaanch", "consent": True, "test": c["key"]}
    out, ok = [], True
    for nm, url in (("website /api", f"{SITE}/api/lead"), ("seedha worker", f"{c['url']}/lead")):
        try:
            r = requests.post(url, json={**body, "via": nm}, headers={"origin": SITE}, timeout=(8, 20))
            j = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
            good = r.status_code == 200 and (j.get("test") or j.get("id"))
            out.append(f"{'✅' if good else '❌'} {nm}: {r.status_code}" + ("" if good else f" {(j.get('error') or r.text[:120])}") +
                       (" (purana worker - jaanch lead bana, bot use band kar dega)" if good and not j.get("test") else ""))
            ok = ok and bool(good)
        except Exception as e:
            out.append(f"❌ {nm}: {str(e)[:120]}")
            ok = False
    try:
        tt = _api_get("tgtest") or {}
        out.append(("✅" if tt.get("ok") else "❌") + " worker → Telegram" + ("" if tt.get("ok") else f": {tt.get('err', '')[:100]}"))
        ok = ok and bool(tt.get("ok"))
    except Exception as e:
        if "404" in str(e):
            out.append("⏳ worker → Telegram: naya worker abhi chadh raha hai (purane mein ye jaanch nahi) - 'services form jaanch' 5 min baad")
        else:
            out.append(f"❌ worker → Telegram: {str(e)[:100]}")
            ok = False
    try:
        lg = (_api_get("log") or {}).get("log", [])[-40:]
        cnt = {}
        for x in lg:
            cnt[x.get("k")] = cnt.get(x.get("k"), 0) + 1
        out.append("Pichhle 7 din form ki koshish: " + (", ".join(f"{k} {v}" for k, v in cnt.items()) or "koi nahi"))
        errs = [x for x in lg if x.get("k") in ("client", "missing", "secret", "ratelimit", "bad_json", "consent")][-6:]
        if errs:
            out.append("Aakhri rukawat: " + "; ".join(f"{x['t'][5:16]} {x['k']} {x.get('w', '')[:60]}" for x in errs))
    except Exception as e:
        out.append("log: naya worker chadhne ke baad milega" if "404" in str(e) else f"log nahi mila ({str(e)[:60]})")
    state.put("svc_selftest", {"ok": ok, "t": now().isoformat(timespec="minutes")})
    return ("✅ Form ka raasta theek" if ok else "🔴 FORM KA RAASTA TOOTA") + "\n" + "\n".join(out)


def _kit_v():
    try:
        return re.search(r"services kit v([\d.]+)", (__import__("pathlib").Path(__file__).parent / "assets" / "svc" / "svc-kit.js").read_text(encoding="utf-8")).group(1)
    except Exception:
        return ""


def ensure_site_cfg():
    """v3.5.1/v3.8.0: website ZIP ne svc-cfg.js ya proxy mita diya ho to dobara likho + deploy."""
    from . import tg, website
    c = _cfg()
    if not c.get("url"):
        return False
    wv = re.search(r"sabhisaab-leads v([\d.]+)", JS).group(1)      # v3.8.5: worker file ka version badla = turant naya worker
    if not c.get("pk") or c.get("wv") != wv:
        tg.say(f"🔧 Services worker v{wv} chadha raha hoon (form, page, jaanch)...")
        c["v380"] = c["v381"] = c["v382"] = 1
        for lid, L in leads().items():                  # v3.8.1 wale purane worker par jaanch ne asli 'Bot jaanch' lead bana diye - band
            if L.get("name") == "Bot jaanch" and lead_state(lid).get("status") not in ("lost", "closed"):
                _event(lid, status="lost", by="bot", why="jaanch lead")
                _push(lid, status="lost")
        _save_cfg(c)
        r_ = deploy()                                   # fail = exception, wv nahi likha -> 30 min baad dobara
        c2 = _cfg()
        c2["wv"] = wv
        _save_cfg(c2)
        return r_
    wrote = _write_site_files(c)
    state.put("svc_kit_v", _kit_v())                    # v3.8.9: naya svc-kit (form jaanch) aaye to usi din likho, agle din ka intezaar nahi
    if not wrote:
        return False
    state.put("site_undeployed", True)
    audit("site_cfg_fix")
    r_ = website.deploy()
    tg.say("🔧 Website ke form ka raasta (svc-cfg/api/gupt page) dobara likha. Deploy: " + (str(r_) if r_ else "line mein (3 min mein apne aap)"))
    threading.Thread(target=lambda: (time.sleep(300), tg.say("🧪 Deploy ke baad form jaanch:\n" + selftest())), daemon=True).start()
    return True


def _api_get(path, **params):
    c = _cfg()
    if not c.get("url"):
        return None
    r = requests.get(f"{c['url']}/{c['key']}/{path}", params=params, timeout=(8, 30))
    r.raise_for_status()
    return r.json()


def sync():
    if not _cfg().get("url") or state.get("svc_off"):
        return 0
    j = _api_get("pull", after=state.get("svc_after") or "lead:0") or {}
    n = 0
    for raw in j.get("leads", []):
        try:
            if ingest(raw) is not None:
                n += 1
        except Exception as e:
            log(f"svc ingest {raw.get('id')}: {e}")
            try:                                            # v3.8.2: card na bane to bhi lead khoye nahi - saada sandesh
                from . import tg
                tg.say(f"🛎 Naya kaam {raw.get('id')} (card banane mein galti: {str(e)[:80]})\n{raw.get('name', '')} · +{raw.get('phone', '')}\n"
                       f"{str(raw.get('message', ''))[:500]}")
            except Exception:
                pass
    if j.get("last"):
        state.put("svc_after", j["last"])
    return n


def demo_stats(day=None):
    j = _api_get("stats", day=day or now().strftime("%Y-%m-%d")) or {}
    out = {}
    for k, v in j.items():
        _, _, demo, ty = k.split(":", 3)
        out.setdefault(demo, {"v": 0, "s": 0, "c": 0})[ty] = v
    return out


# ---------------------------------------------------------------- backup / audit / report
def backup_daily():
    """v3.8.4 (owner: 'pura saal ka data VM par high security se'): roz ek tar.gz, 400 din tak, sirf owner padh sake (chmod 600).
    Privacy niyam (90 din) ke hisaab se: naam/phone/IP/sandesh 90 din ke baad saal-bhar wali copy mein NAHI -
    us copy mein kaam ka hisaab (id, tarikh, kaam, source, code, stage, payment, referral, audit, video record) poora rehta hai."""
    import tarfile, io, os
    if not DIR.exists():
        return None
    YB = BAK.parent / "services_year"
    YB.mkdir(parents=True, exist_ok=True)
    os.chmod(YB, 0o700)
    day = now().strftime("%Y%m%d")
    out = YB / f"services-{day}.tar.gz"
    if out.exists():
        return out
    cut = (now() - datetime.timedelta(days=KEEP_LEAD_DAYS)).isoformat()
    with tarfile.open(out, "w:gz") as tf:
        for f in DIR.iterdir():
            if not f.is_file() or f.suffix not in (".jsonl", ".json"):
                continue
            if f.name in SOCIAL_FILES:                # v3.9.5: saal-bhar copy mein comment/DM ka naam+text kabhi nahi (sirf ginti)
                raw = ("".join(json.dumps(_social_strip(x) if not x.get("wiped") else x, ensure_ascii=False) + "\n"
                               for x in _read(f.name))).encode()
                ti = tarfile.TarInfo(f.name)
                ti.size = len(raw)
                tf.addfile(ti, io.BytesIO(raw))
                continue
            if f.name == "leads.jsonl":
                rows = []
                for x in _read("leads.jsonl"):
                    if x.get("t", "") < cut:
                        x = {k: x.get(k) for k in ("id", "t", "service", "src", "code", "page", "urgent", "care", "ref")}
                    rows.append(json.dumps(x, ensure_ascii=False))
                raw = ("\n".join(rows) + "\n").encode()
                ti = tarfile.TarInfo("leads.jsonl")
                ti.size = len(raw)
                tf.addfile(ti, io.BytesIO(raw))
            else:
                tf.add(f, arcname=f.name)
    os.chmod(out, 0o600)
    for old_ in sorted(YB.glob("services-*.tar.gz"))[:-400]:
        old_.unlink(missing_ok=True)
    return out


def backup():
    if not DIR.exists():
        return
    BAK.mkdir(parents=True, exist_ok=True)
    dst = BAK / now().strftime("%Y%m%d-%H")
    if not dst.exists():
        shutil.copytree(DIR, dst)
    for old in sorted(BAK.iterdir())[:-72]:
        shutil.rmtree(old, ignore_errors=True)


def night_audit():
    bad = []
    ok, n = audit_ok()
    if not ok:
        bad.append(f"🔴 Audit chain TOOTI line {n + 1} par - kisi ne record badla!")
    try:
        _R.clear()
        rates()
    except Exception as e:
        bad.append(f"🔴 {e}")
    paid = {}
    for p_ in _read("payments.jsonl"):
        paid[p_["id"]] = paid.get(p_["id"], 0) + p_["amt"]
    for lid in leads():
        q = (lead_state(lid).get("quote") or {})
        if q and paid.get(lid, 0) > q.get("final", 0):
            bad.append(f"🟡 {lid}: payment ₹{paid[lid]} > quote ₹{q['final']}")
    rows = _read("referral.jsonl")
    changed = False
    _touch = set()
    for r in rows:
        if r.get("status") == "wait" and r.get("due", "") <= now().isoformat():
            r["status"] = "given"
            r["given_at"] = now().isoformat(timespec="seconds")
            changed = True
            _touch.add(r.get("to"))
        elif r.get("status") == "given" and r.get("given_at", r.get("due", "")) < (now() - datetime.timedelta(days=_B()["ref_expiry_days"])).isoformat():
            _touch.add(r.get("to"))
            r["status"] = "expired"
            changed = True
            audit("ref_expired", to=r["to"], credit=r["credit"])
            audit("ref_given", to=r["to"], credit=r["credit"])
    if changed:
        with LOCK:
            _p("referral.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    for lid_ in _touch:
        _push_bonus(lid_)
    cut = (now() - datetime.timedelta(days=KEEP_LEAD_DAYS)).isoformat()
    L = _read("leads.jsonl")
    kept, wiped = [], 0
    try:                                          # v3.9.5: jinka referral bonus baaki - naam/number tab tak (warna bonus kho jaata)
        from . import bonus as _BN
        _keep_ref = set(_BN.active_referrers())
    except Exception:
        _keep_ref = set()
    for x in L:
        if x["id"] in _keep_ref:
            kept.append(x)
            continue
        if x.get("t", "") < cut and x["id"] not in paid and x.get("phone"):
            x.update(phone="", name="(90 din - mitaya)", ip="", message="", fields={})
            wiped += 1
        elif x.get("t", "") < cut and x["id"] in paid and (x.get("message") or x.get("ip") or x.get("fields")):
            x.update(ip="", message="(90 din - sandesh mitaya; bill ke liye naam/number/rakam baaki)", fields={})   # v3.8.7: privacy page jaisa
            wiped += 1
        kept.append(x)
    C_ = _read("calls.jsonl")                     # v3.8.7: owner ke likhe baat-note bhi 90 din baad (ghatna rehti hai, likhawat nahi)
    if any(c.get("note") and c.get("t", "") < cut for c in C_):
        for c in C_:
            if c.get("note") and c.get("t", "") < cut:
                c["note"] = ""
        with LOCK:
            _p("calls.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in C_), encoding="utf-8")
    if wiped:
        with LOCK:
            _p("leads.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in kept), encoding="utf-8")
        audit("privacy_wipe", n=wiped)
    try:
        wipe_social_pii()
    except Exception as e:
        bad.append(f"🟡 comment/DM 30-din safai: {e}")
    return bad


SOCIAL_PII_DAYS = 30            # privacy page section 8: commenter ka naam + comment text max 30 din (DM bhi isi tarah)
SOCIAL_FILES = ("comments.jsonl", "dm.jsonl")
SOCIAL_KEEP = ("t", "pf", "b", "id", "auto", "on", "item", "replied", "lead")      # ginti/report ke liye - koi naam/likhawat nahi


def _social_strip(x):
    u = x.get("u") if isinstance(x.get("u"), dict) else {}
    y = {k: x[k] for k in SOCIAL_KEEP if k in x}
    if u.get("intent"):
        y["intent"] = u.get("intent")
    if isinstance(x.get("id"), str) and x["id"].startswith("dm"):
        y["id"] = "dm-old"                                  # DM message-id se thread pehchana ja sakta hai
    y["wiped"] = True
    return y


def wipe_social_pii(days=SOCIAL_PII_DAYS):
    """v3.9.5 (audit 25 Nov): services comment (comments.jsonl) aur DM (dm.jsonl) mein naam + text HAMESHA reh jaata tha (aur saal-bhar
    backup mein 400 din) - privacy page 30 din kehta hai. 30 din se purani line se naam/username/text/thread hatao; sirf ginti bachti hai."""
    cut = (now() - datetime.timedelta(days=days)).isoformat()
    n = 0
    for fn in SOCIAL_FILES:
        rows = _read(fn)
        if not rows:
            continue
        out, ch = [], 0
        for x in rows:
            if str(x.get("t", "")) < cut and not x.get("wiped"):
                x = _social_strip(x)
                ch += 1
            out.append(x)
        if ch:
            with LOCK:
                _p(fn).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out), encoding="utf-8")
            n += ch
    if n:
        audit("privacy_wipe_social", n=n)
    return n


def report(days=1):
    """Funnel: aaye -> baat -> rate -> haan -> paid -> delivered; kahan se (code=brand, src); comment; video audit."""
    cut = (now() - datetime.timedelta(days=days)).isoformat()
    L = [x for x in leads().values() if x.get("t", "") >= cut[:10]]
    P = [p_ for p_ in _read("payments.jsonl") if p_.get("t", "") >= cut]
    order = ["new", "talk", "rate", "accepted", "paid", "working", "delivered", "feedback"]
    reach = {k: 0 for k in order}
    calls = {c_["id"] for c_ in _read("calls.jsonl")}
    for x in L:
        seen_ = {e.get("status") for e in _read("events.jsonl") if e.get("id") == x["id"]}
        if x["id"] in calls:
            seen_.add("talk")
        for k in order:
            if k == "new" or k in seen_ or (k == "talk" and seen_ & {"rate", "accepted", "paid", "working", "delivered"}):
                reach[k] += 1
    code2b = {"LABH10": "Deals", "NATAK10": "Suno Natak", "MONEY10": "Money", "PAHADI10": "Pahadi"}
    by_src = {}
    for x in L:
        c_ = (x.get("code") or "").upper()
        k = code2b.get(c_) or ("dost (REF)" if c_.startswith("REF-") else (x.get("src") or "seedha")[:24])
        by_src[k] = by_src.get(k, 0) + 1
    lines = [f"🧾 SERVICES - pichhle {days} din",
             "Funnel: " + " → ".join(f"{k} {reach[k]}" for k in ("new", "talk", "rate", "accepted", "paid", "delivered")),
             f"Paisa: ₹{sum(p_['amt'] for p_ in P)} ({len(P)} payment)"]
    if by_src:
        lines.append("Kahan se: " + ", ".join(f"{k} {v}" for k, v in sorted(by_src.items(), key=lambda z: -z[1])))
    cm = [c for c in _read("comments.jsonl") if c.get("t", "") >= cut]
    if cm:
        lines.append(f"Services comment: {len(cm)} (bot ne jawab {sum(1 for c in cm if c.get('auto'))}, aapko {sum(1 for c in cm if not c.get('auto'))})")
    va = [v for v in _read("video_audit.jsonl") if v.get("t", "") >= cut]
    if va:
        lines.append(f"Services video audit: {sum(1 for v in va if v.get('ok'))} pass, {sum(1 for v in va if not v.get('ok'))} ruki")
    try:
        ds = demo_stats()
        if ds:
            top = sorted(ds.items(), key=lambda z: -z[1]["v"])[:8]
            lines.append("Page/demo (aaj): " + "; ".join(f"{d} 👁{s['v']} ⏱{round(s['s'] / max(1, s['v']))}s 👆{s['c']}" for d, s in top))
    except Exception as e:
        lines.append(f"Demo ginti abhi nahi ({str(e)[:60]})")
    wait = [r for r in _read("referral.jsonl") if r.get("status") == "wait"]
    if wait:
        lines.append(f"Referral bonus intezaar mein: {len(wait)}")
    try:
        lines.append(crm_list())
    except Exception:
        pass
    return "\n".join(lines)


def today_report(day=None):
    """v3.8.8: aaj (IST tareekh) ka seedha hisaab - roz 23:58 apne aap + 'services aaj' / 'aaj kitne customer aaye' par."""
    d = day or str(now().date())
    L = [x for x in leads().values() if str(x.get("t", ""))[:10] == d and not str(x.get("phone", "")).endswith("9999999999")]
    E = [e for e in _read("events.jsonl") if str(e.get("t", ""))[:10] == d]
    C = [c for c in _read("calls.jsonl") if str(c.get("t", ""))[:10] == d]
    P = [p_ for p_ in _read("payments.jsonl") if str(p_.get("t", ""))[:10] == d]
    st_ = lambda k: len({e["id"] for e in E if e.get("status") == k})
    src = {}
    for x in L:
        c_ = (x.get("code") or "").upper()
        k = ("video " + c_) if c_ in ("LABH10", "NATAK10", "MONEY10", "PAHADI10") else ("dost ka code" if c_.startswith("REF-") else
             {"manual-call": "phone", "manual-wa": "WhatsApp", "manual-dukaan": "dukaan"}.get(x.get("src", ""), "website"))
        src[k] = src.get(k, 0) + 1
    paid = sum(int(p_.get("amt") or 0) for p_ in P if int(p_.get("amt") or 0) > 0)
    refund = -sum(int(p_.get("amt") or 0) for p_ in P if int(p_.get("amt") or 0) < 0)
    mon = str(d)[:7]
    PM = [p_ for p_ in _read("payments.jsonl") if str(p_.get("t", ""))[:7] == mon]
    lines = [f"📊 Aaj ka services hisaab — {d[8:10]}-{d[5:7]}-{d[:4]}",
             f"👥 Naye customer: {len(L)}" + (" (" + ", ".join(f"{k} {v}" for k, v in sorted(src.items(), key=lambda z: -z[1])) + ")" if src else ""),
             f"📞 Baat: {len({c['id'] for c in C})} · 🧾 Rate bheje: {st_('rate')} · 👍 Haan: {st_('accepted')} · ❌ Mana: {st_('lost')}",
             f"💰 Sale (aaj mila): ₹{paid:,} ({len([p_ for p_ in P if int(p_.get('amt') or 0) > 0])} payment)" + (f" · refund ₹{refund:,}" if refund else ""),
             f"📦 Kaam diya (deliver): {st_('delivered')}",
             f"🗓 Is mahine: ₹{sum(int(p_.get('amt') or 0) for p_ in PM):,} · {len({p_.get('id') for p_ in PM})} kaam"]
    try:
        bh = _read("bahi.jsonl")
        tot = sum(int(r.get("paid") or 0) for r in bh if r.get("e") == "paid") - sum(int(r.get("amt") or 0) for r in bh if r.get("e") == "refund")
        lines.append(f"📒 Shuru se ab tak: ₹{tot:,}")
    except Exception:
        pass
    op = [lid for lid in leads() if lead_state(lid).get("status") in ("new", "talk", "rate", "accepted", "paid", "working")]
    due = [lid for lid in op if str(lead_state(lid).get("due") or "")[:10] <= d and lead_state(lid).get("due")]
    lines.append(f"📂 Khule kaam: {len(op)}" + (f" · ⏰ aaj/beete due: {', '.join(due[:6])}" if due else ""))
    va = [v for v in _read("video_audit.jsonl") if str(v.get("t", ""))[:10] == d]
    if va:
        lines.append(f"🎬 Services video: {sum(1 for v in va if v.get('ok'))} audit pass, {sum(1 for v in va if not v.get('ok'))} ruki")
    cm = [c for c in _read("comments.jsonl") if str(c.get("t", ""))[:10] == d]
    if cm:
        lines.append(f"💬 Comment: {len(cm)} (bot ne jawab {sum(1 for c in cm if c.get('auto'))}, aapko {sum(1 for c in cm if not c.get('auto'))})")
    dm = [x for x in _read("dm.jsonl") if str(x.get("t", ""))[:10] == d]
    if dm:
        lines.append(f"📨 DM: {len(dm)} (number mila = lead {sum(1 for x in dm if x.get('lead'))}, bot ne jawab {sum(1 for x in dm if x.get('replied'))})")
    try:
        from . import leadbox as _LBr
        _sl = _LBr.soft_leads()
        if _sl:
            lines.append(f"⏰ Comment/DM wale (number nahi): {len(_sl)} - '📥 Leads' mein")
    except Exception:
        pass
    try:
        if state.get("svc_tts_bad"):
            lines.append("🩺 Doctor: services awaaz abhi theek ho rahi hai ('services doctor')")
    except Exception:
        pass
    return "\n".join(lines)


# ---------------------------------------------------------------- bot hooks
def tick(run):
    """bot.scheduler har chakkar mein bulata hai. Sasta: sirf samay dekh kar."""
    from . import tg
    if state.get("svc_off"):
        return
    t = time.time()
    if t - state.get("svc_sync_at", 0) > 300:
        state.put("svc_sync_at", t)
        run(sync)
        run(lambda: _safe_wa_sync())
    if t - state.get("svc_rem_at", 0) > 300:              # v3.8.0: yaad dilana + atka hua page-update dobara
        state.put("svc_rem_at", t)
        run(lambda: (_flush_push(), reminders()))
    try:                                         # v3.8.8: services doctor - har 5 min jaanch, bimaar ho tabhi ilaaj
        from . import svcdoctor
        svcdoctor.tick(run)
    except Exception as e:
        log(f"svcdoctor tick: {e}")
    try:                                         # v3.7.0: Instagram account band/khula jaanch (din mein ek baar)
        from . import igguard
        igguard.tick(run)
    except Exception as e:
        log(f"igguard tick: {e}")
    if t - state.get("svc_bak_at", 0) > 3600:
        state.put("svc_bak_at", t)
        run(lambda: (backup(), backup_daily()))
    n = now()
    d = str(n.date())
    if n.strftime("%H:%M") >= "23:20" and state.get("svc_audit_day") != d:
        state.put("svc_audit_day", d)
        def _na():
            bad = night_audit()
            if bad:
                tg.alert("red", "🛡 Services raat ki jaanch:\n" + "\n".join(bad))
        run(_na)
    if (state.get("svc_cfg_day4") != d or _cfg().get("wv") != re.search(r"sabhisaab-leads v([\d.]+)", JS).group(1)
            or state.get("svc_kit_v") != _kit_v()) \
            and _cfg().get("url") and time.time() - state.get("svc_cfg_try", 0) > 1800:        # v3.5.1: website par form ka pata khaali na rahe
        state.put("svc_cfg_day4", d)
        state.put("svc_cfg_try", time.time())
        run(ensure_site_cfg)
    if n.strftime("%H:%M") >= "09:10" and state.get("svc_st_day") != d and _cfg().get("url"):     # roz subah form ki jaanch
        state.put("svc_st_day", d)
        def _st():
            r_ = selftest()
            if r_.startswith("🔴"):
                tg.alert("red", r_)
        run(_st)
    if n.strftime("%H:%M") >= "23:58" and state.get("svc_rep_day") != d:      # v3.8.8: owner - roz raat 11:59 aaj ka hisaab
        state.put("svc_rep_day", d)
        run(lambda: tg.say(today_report(d)))


# ---------------- v3.8.8: Telegram - main menu mein ek "🧾 Services", andar sirf services ke button ----------------
SVC_ROWS = [["📥 Leads"], ["📊 Aaj ka services hisaab", "📂 Khule kaam", "📒 Bahi-khata"],
            ["✍ Manual kaam likho", "🧾 Services 7 din", "🩺 Services doctor"],
            ["🎬 Services namoona", "▶️ Services video chalu", "⏸ Services video band"],
            ["🧪 Form jaanch", "💬 Services comment", "🔊 Awaaz jaanch"],
            ["📅 Season list", "🏖 Services chhutti", "❓ Services madad"],
            ["🗓 Master schedule", "🖼 Services post namoona", "🎟 Bonus"],
            ["⬅️ Main menu"]]
SVC_LABELS = [x for r in SVC_ROWS for x in r] + ["🧾 Services"]
SVC_HELP = """🧾 SERVICES - sab kuch (likh kar bhi chalega)
• Aaj ka hisaab: 'aaj kitne customer aaye' / 'aaj ki sale' (roz raat 11:58 apne aap)
• Kal / hafta / mahina: 'kal ka hisaab', 'services 7 din', 'is mahine ki sale'
• Khule kaam: 'khule kaam' / 'crm'  ·  Ek kaam: 'SH261124APJ1' ya 'lead SH...'
• Phone/WhatsApp/dukaan wala kaam: manual call Ramesh 98XXXXXXXX resume banana hai
• Baat likho: baat SH... kal 5 baje call  ·  Bahi: bahi / bahi SH... / bahi 3210
• Rate: quote SH... 499 naam  ·  Paisa: paid SH... 499 (rasid bhi)  ·  Kaam diya: deliver SH...
• Stage badlo: SH... working (talk/rate/accepted/paid/delivered/closed/lost)
• Video: services video namoona / chalu / band · services chhutti 2 · services seema hatao
• Shabd: services shabd X = Y · Awaaz: services awaaz sudhar X = Y
• Doctor: 'services doctor' (har 5 min apne aap jaanch + ilaaj)"""


def svc_kb():
    from . import tg
    return tg.reply_keyboard(SVC_ROWS)


def lead_brief(lid):
    L = leads().get(lid)
    if not L:
        return f"❓ {lid} nahi mila"
    st = lead_state(lid)
    q = st.get("quote") or {}
    paid = sum(int(p_.get("amt") or 0) for p_ in _read("payments.jsonl") if p_.get("id") == lid)
    return (f"🧾 {lid} — {L.get('name', '')} ({str(L.get('phone', ''))[-4:] and '…' + str(L.get('phone', ''))[-4:]})\n"
            f"Kaam: {(L.get('service') or L.get('message') or '')[:120]}\nStage: {st.get('status', 'new')}"
            + (f" · Rate ₹{q.get('final')}" if q.get("final") else "") + (f" · Mila ₹{paid}" if paid else "")
            + (f" · Due {st.get('due')}" if st.get("due") else "") + f"\nPage: {page_link(lid)}")


def nl(text, run):
    """Likha hua services sawal samjho (localask/fuzzy se PEHLE). Sirf saaf services wale vakya - baaki ko chhod do (None)."""
    from . import tg
    t = (text or "").strip()
    tl = t.lower()
    if t == "🧾 Services" or tl in ("services", "service", "services menu", "service menu", "/services"):
        return tg.say("🧾 Services — neeche sirf services ke button. Likh kar bhi pooch sakte hain (❓ Services madad).", svc_kb())
    if t == "⬅️ Main menu":
        return None                                       # bot apna main menu dikhaye
    m = re.fullmatch(r"(?:lead\s+)?(sh\d{6}[a-z0-9]{4})(?:\s+(?:ka|ki)\s+(?:haal|status|kya hua)\??)?", tl)
    if m:
        return tg.say(lead_brief(m.group(1).upper()))
    simple = {"📊 Aaj ka services hisaab": lambda: today_report(), "📂 Khule kaam": crm_list, "📒 Bahi-khata": lambda: bahi_text(),
              "🧾 Services 7 din": lambda: report(7), "❓ Services madad": lambda: SVC_HELP,
              "✍ Manual kaam likho": lambda: "✍ Phone/WhatsApp/dukaan par aaya kaam aise likhiye:\nmanual call Ramesh 9876543210 PM Kisan form bharna hai\n"
                                            "(call / wa / dukaan) - CRM, customer ka page aur bahi teeno mein darj.",
              "🏖 Services chhutti": lambda: "Chhutti: 'services chhutti 2' (2 din services video nahi) · wapas: 'services chhutti 0'"}
    if t in simple:
        return tg.say(simple[t]())
    if t == "🩺 Services doctor" or tl in ("services doctor", "service doctor", "doctor services"):
        from . import svcdoctor
        return tg.say(svcdoctor.report())
    if t == "💬 Services comment":
        cm = _read("comments.jsonl")[-10:]
        return tg.say("💬 Services video ke aakhri comment:\n" + ("\n".join(
            f"{c.get('t', '')[5:16]} {c.get('platform', '')}: {str(c.get('text', ''))[:60]} → {'bot ne jawab' if c.get('auto') else 'aapko bheja'}"
            for c in cm) or "Abhi koi nahi"))
    alias = {"🎬 Services namoona": "services video namoona", "▶️ Services video chalu": "services video chalu",
             "⏸ Services video band": "services video band", "🧪 Form jaanch": "services form jaanch",
             "🔊 Awaaz jaanch": "services awaaz jaanch", "📅 Season list": "season list"}
    if t in alias:
        return "ALIAS:" + alias[t]
    # likha hua sawal (Hinglish/Hindi)
    if not re.search(r"customer|grahak|ग्राहक|\bsales?\b|\bsel\b|\border|\bleads?\b|services?\b|सर्विस|बिक्री|kitne kaam aaye", tl):
        return None
    if re.search(r"kal (ka|ki|ke) (hisaab|sale|customer|order)|kal kitne|yesterday|कल (का|की|के)", tl):
        return tg.say(today_report(str(now().date() - datetime.timedelta(days=1))))
    if re.search(r"mahin|month|महीन", tl):
        return tg.say(report(30))
    if re.search(r"hafte|hafta|week|7 din|सप्ताह|हफ्ते", tl):
        return tg.say(report(7))
    if re.search(r"aaj|today|आज|abhi tak", tl) or re.search(r"kitne customer|kitni sale|kitna paisa|hisaab", tl):
        return tg.say(today_report())
    if re.search(r"khule|baaki|pending|chal rahe|crm", tl):
        return tg.say(crm_list())
    return None


def on_text(t, run):
    from . import tg
    tl = t.lower().strip()
    r = on_text_crm(t, run)
    if r is not None:
        return r
    if tl in ("services chalu", "services shuru"):
        state.put("svc_off", False)
        run(lambda: tg.say(deploy()))
        return True
    if tl == "services band":
        state.put("svc_off", True)
        return tg.say("⏸ Services desk ruka (form ka message phir bhi worker mein surakshit rahega).")
    if tl in ("services report", "services haal", "service report"):
        run(lambda: tg.say(report(1)))
        return True
    m = re.match(r"services report (\d+)", tl)
    if m:
        run(lambda: tg.say(report(int(m.group(1)))))
        return True
    m = re.match(r"quote (sh\w+) (\d+)\s*(.*)", t, re.I)
    if m:
        audit("override", id=m.group(1).upper(), price=int(m.group(2)))
        run(lambda: draft(m.group(1).upper(), int(m.group(2)), m.group(3).strip()))
        return True
    m = re.match(r"paid (sh\w+) (\d+)", tl)
    if m:
        return tg.say(mark_paid(m.group(1).upper(), m.group(2)))
    m = re.match(r"refund (sh\w+) (\d+)", tl)
    if m:
        return tg.say(mark_refund(m.group(1).upper(), m.group(2)))
    m = re.match(r"lead (sh\w+)", tl)
    if m:
        lid = m.group(1).upper()
        L = leads().get(lid)
        return tg.say(json.dumps({**(L or {}), "state": lead_state(lid)}, ensure_ascii=False, indent=1)[:3500]
                      if L else f"❓ {lid} nahi mila")
    m = re.match(r"rate (.+)", tl)
    if m and not tl.startswith("rate card"):
        items, red = classify(m.group(1))
        if red:
            return tg.say(f"🔴 {red} - nahi lena")
        return tg.say("\n".join(f"{i['name']}: ₹{i['price']} (floor ₹{i['floor']}, market ₹{i['market'][0]}-{i['market'][1]})"
                                for i in items) or "Rate list mein nahi - custom quote")
    return None


def on_callback(rest, run=None):
    from . import tg
    act, _, lid = rest.partition(":")
    if act == "vn":                                  # v3.8.4: namoona - brand chuna
        from . import svcvideo
        return svcvideo.namoona(lid, run or (lambda f: threading.Thread(target=f, daemon=True).start()))
    if lid not in leads():
        return tg.say(f"❓ {lid} nahi mila")
    if act == "ok":
        return tg.say(send_rate(lid))
    if act in ("cu", "cn", "cb"):                       # call log: uthaya / nahi uthaya / baad mein
        what = {"cu": "uthaya", "cn": "nahi uthaya", "cb": "baad mein"}[act]
        _append("calls.jsonl", {"id": lid, "r": what, "t": now().isoformat(timespec="seconds")})
        if act == "cu" and lead_state(lid).get("status") in ("draft", "manual", None):
            _push(lid, status="talk")
        _event(lid, call=what)
        nxt = {"cu": "Kaam samajh aa gaya to rate wala ✅ button dabayein (ya quote " + lid + " <rupaye> <naam>).",
               "cn": "Bot 3 ghante baad yaad dilayega.", "cb": "Bot kal subah yaad dilayega."}[act]
        return tg.say(f"📞 {lid}: {what} - likh liya. {nxt}")
    if act == "no":
        _event(lid, status="declined", by="owner")
        _push(lid, status="lost")
        L = leads()[lid]
        msg = (f"Namaste {L.get('name', '')} ji, aapke sandesh ke liye dhanyavaad. Ye kaam hum niyam/suraksha ki wajah se "
               "nahi lete. Iski jagah website, resume, form madad, billing app jaisa kaam chahiye to zaroor batayein 🙏")
        return tg.say(f"Mana ka message (tap = WhatsApp):\n{_wa(L['phone'], msg)}")
    return None


def crm_list():
    """Khule kaam stage ke hisaab se (umr ke saath)."""
    out = {}
    for lid, L in leads().items():
        st = lead_state(lid).get("status") or "new"
        if st in ("closed", "lost", "declined", "red", "refunded", "feedback"):
            continue
        age = (now() - datetime.datetime.fromisoformat(L["t"].replace("Z", "+00:00")).astimezone(IST)).days
        out.setdefault(st, []).append(f"{lid} {L.get('name', '')[:14]} {age}d")
    if not out:
        return "📋 CRM: koi khula kaam nahi."
    return "📋 CRM (khule kaam)\n" + "\n".join(f"• {k}: " + ", ".join(v[:12]) for k, v in out.items())


def reminders():
    """5 min / 3 ghante / 24 ghante / 48 ghante wali yaad - har kaam par ek hi baar har tarah ki."""
    from . import tg
    sent = {(r["id"], r["k"]) for r in _read("reminded.jsonl")}
    calls = {}
    for c_ in _read("calls.jsonl"):
        calls[c_["id"]] = c_
    n_ = now()
    msgs = []
    for lid, L in leads().items():
        st = lead_state(lid)
        s_ = st.get("status") or "new"
        try:
            t0 = datetime.datetime.fromisoformat(L["t"].replace("Z", "+00:00")).astimezone(IST)
        except Exception:
            continue
        mins = (n_ - t0).total_seconds() / 60
        def want(k, cond, text):
            if cond and (lid, k) not in sent:
                msgs.append(text)
                _append("reminded.jsonl", {"id": lid, "k": k, "t": n_.isoformat(timespec="seconds")})
        talked = lid in calls or st.get("call")
        want("5m", s_ in ("draft", "manual") and not talked and 5 <= mins < 180,
             f"⏰ {lid} ({L.get('name', '')}) - 5 min ho gaye, abhi tak baat nahi. Jaldi jawab = kaam milne ka zyada mauka.")
        c_ = calls.get(lid) or {}
        if c_.get("r") == "nahi uthaya":
            ct = datetime.datetime.fromisoformat(c_["t"])
            want("3h:" + c_["t"], (n_ - ct).total_seconds() > 3 * 3600, f"📞 {lid} - 3 ghante pehle call nahi uthi thi, dobara try karein.")
        if c_.get("r") == "baad mein":
            ct = datetime.datetime.fromisoformat(c_["t"])
            want("bd:" + c_["t"], n_.date() > ct.date() and n_.hour >= 9, f"📞 {lid} - kal 'baad mein' bola tha, aaj baat karein.")
        want("24h", s_ in ("draft", "manual", "talk") and mins > 1440, f"🕐 {lid} - 24 ghante se rate nahi gaya.")
        if s_ == "rate":
            want("48h", mins > 2880, f"🕐 {lid} - rate bheje 2 din, customer ne haan nahi kaha. Ek baar WhatsApp karein: {wa_link(lid)}")
        due = st.get("due") or ""
        if s_ == "working" and due:
            want("due:" + due, n_.strftime("%Y-%m-%d") >= (datetime.date.fromisoformat(due) - datetime.timedelta(days=1)).isoformat(),
                 f"📦 {lid} - delivery {due} ko hai.")
    if msgs:
        tg.say("\n".join(msgs[:15]))
    return len(msgs)


def on_text_crm(t, run):
    """v3.8.0 naye command (owner)."""
    from . import tg
    tl = t.lower().strip()
    m = re.match(r"manual\s+(?:(call|phone|wa|whatsapp|dukaan|shop|milne)\s+)?(.+?)\s+((?:\+?91[\s-]?)?[6-9](?:[\s-]?\d){9})\s+(.{3,})$", t.strip(), re.I)
    if m:
        how = {"phone": "call", "whatsapp": "wa", "shop": "dukaan", "milne": "dukaan"}.get((m.group(1) or "call").lower(), (m.group(1) or "call").lower())
        try:
            lid = manual_add(m.group(2).strip(), m.group(3), m.group(4).strip(), how)
        except Exception as e:
            return tg.say(f"⛔ Manual kaam nahi bana: {e}\nTareeka: manual call Ramesh 98XXXXXXXX resume banana hai")
        return tg.say(f"✍ Manual kaam {lid} CRM + bahi mein darj ({how}). Upar card se rate bhejiye — customer ko bhi apna page milega:\n{page_link(lid)}")
    if tl.startswith("manual ") and tl not in ("manual sitemap",):
        return tg.say("Tareeka: manual [call/wa/dukaan] <naam> <mobile 10 ank> <kaam>\nJaise: manual call Ramesh 9876543210 PM Kisan form bharna hai")
    m = re.match(r"baat (sh\w+)\s+(.{2,})$", t.strip(), re.I)
    if m:
        lid = m.group(1).upper()
        if lid not in leads():
            return tg.say(f"❓ {lid} nahi mila")
        _append("calls.jsonl", {"id": lid, "t": now().isoformat(timespec="seconds"), "r": "baat", "note": m.group(2)[:500]})
        _bahi(lid, "baat")                     # bahi mein sirf "baat hui" - likha note 90 din baad mitta hai (privacy)
        return tg.say(f"📝 {lid}: baat darj. (Bahi mein 'baat hui' hamesha; likha note 90 din tak - privacy niyam.)")
    m = re.match(r"bahi\s*(\S*)$", tl)
    if m:
        return tg.say(bahi_text(m.group(1)))
    m = re.match(r"services upi (\S+@\S+)$", tl)
    if m:
        c = _cfg()
        c["upi"] = m.group(1)
        _save_cfg(c)
        audit("upi_set")
        run(lambda: (ensure_site_cfg(), tg.say("✅ UPI set. Ab customer ke 'Haan' dabate hi uske page par isi UPI ka QR (amount bhara) dikhega.")))
        return True
    m = re.match(r"season add (\d{4}-\d{2}-\d{2})\s*\|\s*(.+?)\s*\|\s*([a-z0-9-]+)\s*\|\s*(https://\S+)$", t.strip(), re.I)
    if m:
        d_, nm, it, src = m.groups()
        if it.lower() not in rates()["by"]:
            return tg.say(f"❓ kaam '{it}' rate list mein nahi")
        if not re.search(r"\.(gov|nic)\.in(/|$)", src):
            return tg.say("⛔ Sirf sarkari (.gov.in / .nic.in) link wali last date maani jaati hai - galat date wali video nahi banegi.")
        L = season_list()
        L.append({"date": d_, "name": nm[:80], "item": it.lower(), "source": src, "by": "owner"})
        SEASON_F.parent.mkdir(parents=True, exist_ok=True)
        SEASON_F.write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding="utf-8")
        audit("season_add", date=d_, item=it.lower())
        return tg.say(f"✅ Season: {nm} ({d_}) - 7 din pehle services video is kaam par banegi.")
    if tl in ("season list", "services season"):
        L = season_list()
        return tg.say("📅 Season (last date):\n" + ("\n".join(f"• {x['date']} {x['name']} → {x['item']}" for x in L) or "khaali") +
                      "\nJodna: season add 2026-12-31 | NSP scholarship last date | m-scholar | https://scholarships.gov.in/")
    m = re.match(r"services telegram @?([a-z0-9_]{5,32})$", tl)
    if m:
        c = _cfg()
        c["tg"] = m.group(1)
        _save_cfg(c)
        run(ensure_site_cfg)
        return tg.say(f"✅ Website par 'Telegram' button: t.me/{m.group(1)} (customer seedha aapko message karega). Hatane ke liye: services telegram hatao")
    if tl == "services telegram hatao":
        c = _cfg()
        c.pop("tg", None)
        _save_cfg(c)
        run(ensure_site_cfg)
        return tg.say("✔ Telegram button hata diya")
    if tl in ("services form jaanch", "form jaanch", "services form test"):
        run(lambda: tg.say(selftest()))
        return True
    if tl in ("services crm", "crm"):
        return tg.say(crm_list())
    m = re.match(r"(?:crm )?(sh\w+) (new|talk|rate|accepted|paid|working|delivered|feedback|closed|lost)$", tl)
    if m:
        return tg.say(set_stage(m.group(1).upper(), m.group(2)))
    m = re.match(r"crm (sh\w+) (?:amount|rakam) (\d+)$", tl)
    if m:
        lid = m.group(1).upper()
        q = dict(lead_state(lid).get("quote") or {})
        if not q:
            return tg.say(f"⛔ {lid}: pehle quote banayein")
        q["final"] = int(m.group(2))
        q["advance"] = min(q.get("advance") or q["final"], q["final"])
        _event(lid, quote=q, by="owner", override="amount")
        _push(lid, quote={k: q.get(k) for k in ("name", "final", "advance", "days", "base", "off", "valid", "note")},
              pay_amt=q["advance"])
        return tg.say(f"✔ {lid}: rakam ₹{q['final']} (page par bhi). Log mein darj.")
    m = re.match(r"crm (sh\w+) note (.+)$", t, re.I)
    if m:
        _event(m.group(1).upper(), note=m.group(2)[:300], by="owner")
        return tg.say("✔ note likha")
    m = re.match(r"crm (sh\w+) due (\d{4}-\d{2}-\d{2})$", tl)
    if m:
        return tg.say(set_stage(m.group(1).upper(), lead_state(m.group(1).upper()).get("status") or "working", due=m.group(2)))
    m = re.match(r"pay (sh\w+)$", tl)                                # one-click: customer ki haan ka intezaar kiye bina QR khol do
    if m:
        lid = m.group(1).upper()
        if lead_state(lid).get("status") == "draft":
            tg.say(send_rate(lid))
        return tg.say(set_stage(lid, "accepted", upi=_cfg().get("upi", "")) + " - QR customer ke page par khul gaya.")
    m = re.match(r"deliver (sh\w+)\s*(.*)$", t, re.I)
    if m:
        lid = m.group(1).upper()
        if lid not in leads():
            return tg.say(f"❓ {lid} nahi mila")
        set_stage(lid, "delivered", deliver_note=m.group(2)[:300])
        run(lambda: files_delete(lid))
        L = leads()[lid]
        msg = (f"Namaste {L.get('name', '')} ji 🙏 aapka kaam ({lid}) taiyaar hai. Ek baar dekh kar apne page par "
               f"star de dijiye - isse doosron ko bharosa milta hai:\n{page_link(lid)}")
        return tg.say(f"📦 {lid} delivered. Customer ko batane ke liye tap:\n{_wa(L['phone'], msg)}")
    m = re.match(r"(?:aur kaam|repeat) (sh\w+)$", tl)                  # 30 din baad - SIRF owner ke tap se
    if m:
        lid = m.group(1).upper()
        L = leads().get(lid)
        if not L:
            return tg.say(f"❓ {lid} nahi mila")
        msg = (f"Namaste {L.get('name', '')} ji 🙏 Sab Hisaab se. Pichhla kaam theek chal raha hai? Koi aur digital kaam ho "
               f"(form, resume, bill, website...) to bas Hindi mein likh dijiye.")
        return tg.say(f"Tap = WhatsApp (sirf aap bhejenge):\n{_wa(L['phone'], msg)}")
    return None

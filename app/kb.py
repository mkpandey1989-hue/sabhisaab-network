"""v2.0: Bot ka gyaan-bhandaar - har sawaal par Gemini ko pakki jaankari (pehle sirf 4,000 akshar jaata tha).
Static: app/kb.md (niyam, policy, seema). Dynamic: website ke page, pending index, khule kaam, niyam, plan, upgrade.
Tools (sirf PADHNA): Gemini 'need' maange to bot ye chala kar dobara sochta hai - jaise Chowkidar."""
import datetime
import json
import pathlib
from . import state
from .config import SITE

STATIC = pathlib.Path(__file__).with_name("kb.md")


def static():
    try:
        return STATIC.read_text(encoding="utf-8")
    except Exception:
        return ""


def dynamic():
    out = []
    try:
        from . import siteknow
        pg = siteknow.pages()
        if pg:
            ni = siteknow.not_indexed()
            out.append(f"WEBSITE ABHI: {len(pg)} HTML page, sitemap mein {sum(1 for v in pg.values() if v.get('in_sitemap'))}; "
                       f"Google index nahi: {len(ni)} -> " + ", ".join(SITE + "/" + x for x in ni[:12]))
    except Exception:
        pass
    td = [x.get("x", "")[:90] for x in (state.get("todo") or [])][:12]
    if td:
        out.append("KHULE KAAM: " + " | ".join(td))
    rl = [r.get("rule", "")[:100] for r in (state.get("rules") or [])][-12:]
    if rl:
        out.append("OWNER KE PAKKE NIYAM: " + " | ".join(rl))
    si = state.get("seo_ideas") or {}
    if si:                                       # v2.0.3: SEO diary ke topic sujhaav (plan banate waqt)
        out.append("SEO DIARY SUJHAAV (doosre channel se seekh): " + " | ".join(f"{b}: {', '.join(v[:3])}" for b, v in si.items()))
    up = state.get("upgrade_last") or {}
    if up:
        out.append(f"AAKHRI KHUD-UPGRADE: {up.get('t', '')} {up.get('summary', '')[:200]}")
    au = state.get("audit") or {}
    if au.get("probs"):
        out.append("SUBAH KI JAANCH KI DIKKAT: " + "; ".join(au["probs"])[:400])
    return "\n".join(out)


def text():
    return (static() + "\n" + dynamic())[:9000]


# ---------- padhne wale tools (Gemini 'need' se) ----------
def run_tool(name, arg=""):
    arg = (arg or "").strip()
    try:
        if name == "site_page":
            from . import siteknow
            hits = siteknow.find(arg)
            return "\n".join(f"/{k}: {v['title']} | {v['words']} shabd | lastmod {v['lastmod']} | "
                             f"index={'haan' if v.get('indexed') else ('nahi: ' + v.get('why', '') if v.get('indexed') is False else '?')}"
                             for k, v in hits) or "page nahi mila"
        if name == "site_age":                                    # v3.9.8: 'kitne page purane / kitne din se update nahi' - asli ginti
            return site_age_text()
        if name == "plan":
            d = arg or str(datetime.date.today() + datetime.timedelta(days=1))
            return json.dumps((state.get("plan") or {}).get(d) or (state.get("plan_pending") or {}).get(d) or {}, ensure_ascii=False)
        if name == "diary":
            from . import diary
            day = arg or str(datetime.date.today())
            return "\n".join(f"{r['t'][11:16]} {r['kind']}: {r['text'][:120]}" for r in diary.recent(600) if r["t"][:10] == day)[-3000:]
        if name == "todo":
            from . import tasks
            return tasks.report()[:3000]
        if name == "traffic":
            from . import website
            return website.traffic_smart() if int(arg or 1) == 1 else website.traffic(int(arg or 1))   # v2.6.0: link-wise bhi
        if name == "pinterest":                                   # v2.6.1: 'Pinterest par kitne logo ne dekha'
            from . import pinterest
            return pinterest.analytics_summary(int(arg or 30))
        if name == "rates":                                       # v2.6.1: sarkari dar ka haal (factwatch)
            from . import factwatch
            return factwatch.report()
        if name == "policy":                                      # v2.6.1: platform policy/API badlaav
            from . import policywatch
            return policywatch.report()
        if name == "doctor":
            from . import siteknow
            return siteknow.doctor(arg.strip("/") or None)
        if name == "videos":
            from . import growth
            return growth.video_detail(5)
        if name == "upgrade":
            from . import upgrader
            return upgrader.report()
        if name == "seo":
            from . import marketing
            return marketing.gsc_ideas()
        if name == "web":
            from .brain import ask_grounded
            a, src = ask_grounded("Short Hinglish answer, exact dates in IST: " + arg)
            return a[:1500] + "\nSource: " + "; ".join(src[:3])
    except Exception as e:
        return f"{name} nahi chala: {str(e)[:150]}"
    return "aisa tool nahi"


TOOLS = ("site_page <keyword>, plan <YYYY-MM-DD>, diary <YYYY-MM-DD>, todo, traffic <days>, doctor <slug optional>, "
         "videos, upgrade, seo, web <question>, pinterest <days>, rates, policy, site_age")


def site_age_text():
    """v3.9.8 (owner 1 Dec: Gemini ne '120 din se update nahi' aur 'kamiyan' khud gin kar bata di): asli ginti repo ke page se."""
    import re as _re
    from . import website
    today = datetime.date.today()
    b = {"<=60": 0, "61-90": 0, "91-120": 0, ">120": 0}
    old = []
    for f in sorted((website.DIR / "site").glob("*.html")):
        m = _re.search(r'"dateModified":\s*"(\d{4}-\d\d-\d\d)', f.read_text(encoding="utf-8", errors="ignore"))
        if not m:
            continue
        a = (today - datetime.date.fromisoformat(m.group(1))).days
        b["<=60" if a <= 60 else "61-90" if a <= 90 else "91-120" if a <= 120 else ">120"] += 1
        old.append((a, f.stem))
    old.sort(reverse=True)
    return ("Page ki aakhri update (dateModified, asli): " + ", ".join(f"{k} din: {v}" for k, v in b.items())
            + ". Sabse purane: " + ", ".join(f"/{s} ({a} din)" for a, s in old[:5])
            + ". Niyam: tool/calculator page sirf tareekh badalne se taaza nahi hote - Google nakli taazgi pasand nahi karta;"
              " sirf samay se badalne wale page (rate, niyam, yatra) ka content sach mein badalna chahiye.")

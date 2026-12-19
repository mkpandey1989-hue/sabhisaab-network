"""v3.4.4 (16 Nov 2026 raat) - owner: "roz kahin na kahin kuch fail - ek fully automatic audit banao jo daily khud problem
sort out kare".

AUTO-DOCTOR: roz 05:40 (aur 'auto doctor' likhne par) har hissa JAANCHTA hai aur jo SURAKSHIT tareeke se theek ho sakta hai wo
KHUD theek karta hai. Phir ek hi sandesh: 🔧 khud theek kiya | ❌ aapka kaam (step-wise) | ✅ baaki sab theek.
Niyam: (1) sirf pehle se bane, jaanche hue raaste dobara chalata hai (deploy, /jawab publish, Bing sitemap, Threads token, owner-mode,
Google-jaanch) - naya content kabhi nahi likhta; (2) har sudhaar audit gate se (website._apply_zip / deploy jaise pehle);
(3) koi bhi jaanch fail ho to baaki chalti rehti hain; (4) ek din mein ek hi baar khud chalta hai.
"""
import datetime
import json
import re
import shutil
import time

import requests

from . import state, tg
from .config import IST, SITE, DATA
from .log import log

HHMM = "05:40"


def _get(url, timeout=25):
    return requests.get(url, timeout=timeout, headers={"User-Agent": "SabHisaab-autodoctor", "Cache-Control": "no-cache"})


def run(manual=False, quiet=False):
    from . import website
    fixed, need, ok, botwork = [], [], [], []

    def chk(name, fn):
        try:
            fn()
        except Exception as e:                 # v3.9.6: owner ko kaam nahi - pehle khud ilaaj + ek baar dobara jaanch
            log(f"autodoctor {name}: {e}")
            h = heal(str(e))
            try:
                if not h:
                    raise e
                fn()
                fixed.append(f"{name}: jaanch gir rahi thi ({str(e)[:60]}) → {'; '.join(h)} → ab theek")
            except Exception as e2:
                botwork.append(f"{name}: jaanch fail ({str(e2)[:80]}) - bot har 2 ghante khud dobara; 3 din na sudhre to ESCALATE (Claude)")

    # 0) v3.4.27: jin video ki file mit chuki (purana data/stock) - unhe 'kharab' (roz 'AAPKA KAAM' mein faltu na aayein)
    def broken():
        from . import pipeline as _P
        br = _P.sweep_broken()
        if br:
            fixed.append(f"{len(br)} purani video ki file VM par nahi thi - suchi se hata di ({', '.join(br)})")
    chk("purani video", broken)

    # 1) website zinda + sitemap live = VM wali (kam ho to dobara deploy)
    def site():
        r = _get(SITE + "/")
        if r.status_code != 200:
            website.deploy()
            r2 = _get(SITE + "/")
            (fixed if r2.status_code == 200 else need).append(
                f"Website khul nahi rahi thi (HTTP {r.status_code}) → dobara deploy " + ("✅ ab khul rahi" if r2.status_code == 200 else
                "❌ phir bhi nahi - Cloudflare Pages → Deployments dekhein"))
            return
        live = website.live_sitemap_urls() or set()
        loc = (website.DIR / "site" / "sitemap.xml").read_text(encoding="utf-8").count("<url>")
        if live and len(live) < loc:
            website.deploy()
            live2 = website.live_sitemap_urls() or set()
            (fixed if len(live2) >= loc else need).append(
                f"Live sitemap mein {len(live)} URL, VM par {loc} → dobara deploy: ab {len(live2)}")
        else:
            ok.append(f"Website + sitemap ({len(live)} URL)")
    chk("Website", site)

    # 2) /jawab: naya jawab atka ho to dobara chadhao
    def jawab():
        from . import answers
        if not state.get("jawab_site_on"):
            return
        if state.get("answer_dirty"):
            r = answers.publish_site(force=True)
            # v3.9.9 (chat 7 Dec 09:49): 'ZIP pehle se lagi hui hai ... Kuch nahi badla' = website par wahi hai (answers ise
            # sahi maan kar dirty hata deta hai) - 'nahi' shabd se jhootha "/jawab audit mein ruka" aata tha
            good = ("pehle se lagi" in str(r)) or not any(w in str(r).lower() for w in ("fail", "ruk", "error", "nahi", "pushti baaki"))
            if good:
                fixed.append(f"/jawab par naya jawab atka tha → {str(r)[:160]}")
            else:                                   # v3.4.40: owner ka kaam nahi (wo kuch kar hi nahi sakta) - bot ka kaam, ESCALATE mein
                botwork.append("/jawab audit mein ruka - bot har 30 min khud dobara chadhata hai; 3 baar fail = ESCALATE (Claude). "
                               "Wajah: " + re.sub(r"\s+", " ", str(r))[-160:])
        else:
            ok.append("/jawab")
    chk("/jawab", jawab)

    # 3) Bing sitemap ginti barabar (warna khud dobara bhejo)
    def bing():
        r = website.bing_feed(why="auto-doctor")
        if not r:
            return
        (fixed if "dobara bheja" in r else ok).append(r.replace("🗺 ", ""))
    chk("Bing", bing)

    # 4) Google index ka data aaj/kal ka? Purana -> jaanch dobara chalao
    def gidx():
        try:
            d = json.loads((website.DIR / "state" / "daily.json").read_text()).get("day")
        except Exception:
            d = None
        old = str(datetime.date.today() - datetime.timedelta(days=1))
        if not d or d < old:
            if website._DAILY["on"]:                     # v3.9.7: pehle se chal rahi - jhootha "dobara shuru" nahi
                ok.append(f"Google index jaanch abhi chal rahi (aakhri {d})")
                return
            er = state.get("site_daily_err") or {}
            if isinstance(er, dict) and er.get("e"):     # pichhli baar gir gayi thi -> pehle ilaaj, phir chalao
                fixed.extend(heal("daily.py " + str(er.get("e"))) or [])
            import threading
            threading.Thread(target=website.daily, daemon=True).start()
            fixed.append(f"Google index jaanch purani thi ({d}) → dobara shuru (report 30-60 min mein)")
        else:
            ok.append(f"Google index jaanch ({d})")
    chk("Google index", gidx)

    # 5) Threads token taaza (60 din) - khud refresh
    def threads():
        from . import threads as TH
        r = TH.refresh_all() or []
        bad = [x for x in r if x.startswith("🔴")]
        if bad:
            need.extend(x + " → bot mein 'threads login' / Claude ko screenshot" for x in bad)
        elif r:
            fixed.extend(r)
        else:
            ok.append("Threads login")
    chk("Threads", threads)

    # 6) Owner-mode / tracking sudhaar website par laga hai?
    def track():
        from . import trackfix
        r = trackfix.apply()
        if r and r.startswith("✅"):
            fixed.append("Owner-mode/tracking sudhaar website par dobara lagaya")
            state.put("trackfix_owner", True)
        elif r:
            need.append(r)
        else:
            ok.append("Owner-mode")
    chk("Owner-mode", track)

    # 7) Disk - 85% se upar to purane namoone/render saaf
    def disk():
        u = shutil.disk_usage(str(DATA))
        pct = u.used * 100 // max(1, u.total)
        if pct >= 85:
            from . import studio
            n = studio.cleanup(days=1)
            u2 = shutil.disk_usage(str(DATA))
            p2 = u2.used * 100 // max(1, u2.total)
            (fixed if p2 < 85 else need).append(f"Disk {pct}% bhari → {n} purane namoone mitaye, ab {p2}%"
                                                 + ("" if p2 < 85 else " - 'vm audit' likhein"))
        else:
            ok.append(f"Disk {pct}%")
    chk("Disk", disk)

    # 8) Atki video: manzoor hui, samay 2 ghante pehle nikal gaya, par gayi nahi
    def stuck():
        from . import pipeline
        now = pipeline.now()
        bad = []
        for jid, j in (pipeline.jobs() or {}).items():
            if j.get("status") in ("approved", "queued") and j.get("slot"):
                try:
                    sl = datetime.datetime.fromisoformat(j["slot"])
                except Exception:
                    continue
                if now - sl > datetime.timedelta(hours=2) and not (j.get("done") or {}).get("youtube"):
                    if not j.get("ad_kick") and now - sl < datetime.timedelta(hours=20):   # v3.9.5: pehle khud dobara upload, owner ko nahi
                        pipeline.save_job(jid, {**j, "status": "approved", "now": True, "ad_kick": 1})
                        fixed.append(f"{jid} ({j.get('brand')}) samay nikalne ke baad bhi atki thi → khud dobara upload line mein")
                        continue
                    bad.append(f"{jid} ({j.get('brand')}, {sl:%d %b %H:%M})")
        if bad:
            need.append("Ye manzoor video samay nikalne ke 2 ghante baad bhi nahi gayi: " + ", ".join(bad[:5])
                        + " → '⏳ Pending' dabayein; wahan '🚀 Abhi daalo' ya '❌ Mat daalo'")
        else:
            ok.append("Video line")
    chk("Video", stuck)

    # 9) v3.4.7: Claude ke jaanche website sudhaar (ek baar, audit gate) - /uttarakhand toote link, FIRE title, TDEE guide link
    def sitefix():
        from . import webfix as sitepatch
        r = sitepatch.apply()
        if r and r.startswith("⚠️"):
            need.append(r)
        elif r:
            fixed.append(r)
    chk("Website sudhaar", sitefix)

    # 10) v3.4.7: aaj ki Google indexing suchi gayi? (11:40 ke baad, din mein ek baar - na gayi ho to khud bhejo)
    def idx():
        from . import idxlink
        if idxlink.due():
            state.put("idx_day", str(datetime.date.today()))
            r = idxlink.run()
            if r:
                tg.say(r)
            elif (state.get("idx_last") or {}).get("day") == str(datetime.date.today()):
                fixed.append("Aaj ki Google indexing suchi (poore link) bheji")
    chk("Indexing link", idx)

    # 11) v3.4.42: website deploy 45 min se line mein / fail -> abhi deploy (alag SITE line, audit gate ke saath)
    def deploy_stuck():
        und = state.get("site_undeployed")
        tried = float(state.get("deploy_try_at") or 0)
        if und and time.time() - tried > 45 * 60 and not website.busy():
            r = website.deploy()
            (fixed if str(r).startswith("✅") else botwork).append(f"Website badlaav live nahi tha → deploy: {str(r)[:120]}")
        else:
            ok.append("Deploy")
    chk("Deploy", deploy_stuck)

    # 12) v3.4.42: comment ke jawab ki line atki (2 ghante se purane) -> abhi bhejo
    def replies():
        from . import growth
        q = state.get("reply_queue") or []
        old_ = [x for x in q if x.get("at", 0) < time.time() - 2 * 3600]
        if old_:
            growth.reply_tick()
            fixed.append(f"Comment ke {len(old_)} atke jawab bheje")
        else:
            ok.append("Comment jawab")
    chk("Comment jawab", replies)

    # 13) v3.4.42: koi kaam 90 min se zyada atka (WORK line) -> sirf khabar (bhaari video render 40-60 min normal)
    def stuck_work():
        w = state.get("working_on") or ""
        seen = state.get("ad_work_seen") or {}
        if w and seen.get("w") == w and time.time() - float(seen.get("t") or 0) > 90 * 60:
            botwork.append(f"Ek kaam 90 min se chal raha: {w[:80]} - na ruke to '🩺 Sab theek?' / restart")
        elif w and seen.get("w") != w:
            state.put("ad_work_seen", {"w": w, "t": time.time()})
        else:
            ok.append("Kaam line")
    chk("Kaam line", stuck_work)

    state.put("ad_last", {"at": time.time(), "fixed": len(fixed), "need": len(need)})
    if quiet:                                   # v3.4.42: har 2 ghante wali chhoti jaanch - sirf naya ho to khabar (shor nahi)
        import hashlib as _hl
        k_ = _hl.md5(json.dumps([need, botwork], ensure_ascii=False).encode()).hexdigest()
        same = state.get("ad_quiet_key") == k_
        state.put("ad_quiet_key", k_)
        if not fixed and (same or not (need or botwork)):
            return None
    if not manual and not fixed and not need and not botwork:
        log("autodoctor: sab theek")
        return None
    L = [f"🩺 AUTO-DOCTOR ({datetime.datetime.now(IST):%d %b %H:%M}) - roz ki khud-jaanch + khud-sudhaar"]
    if fixed:
        L.append("\n🔧 KHUD THEEK KIYA:")
        L += [f"• {x}" for x in fixed]
    if need:
        L.append("\n❌ AAPKA KAAM:")
        L += [f"• {x}" for x in need]
    if botwork:
        L.append("\n🤖 BOT KHUD KAR RAHA (aapka kuch nahi):")
        L += [f"• {x}" for x in botwork]
    L.append(f"\n✅ Theek: {', '.join(ok)}" if ok else "")
    return "\n".join(x for x in L if x)


# ---------------- v3.9.6 (owner 26 Nov: "autodoctor ko power do - jaise hi error aaye turant khud start ho, bina approval") ----------------
# kick(): har laal/peeli galti (tg.alert) + WORK line ki har galti par. Loop 3 min baad chhoti jaanch + heal() chalata hai.
# Seema: din mein max 12 turant-daur, do daur ke beech 20 min (loop nahi). Sirf jaane-pehchaane SURAKSHIT ilaaj; trading kabhi nahi.
KICK_GAP = 20 * 60
KICK_MAX_DAY = 12


def kick(why=""):
    try:
        k = state.get("ad_kick") or {}
        if time.time() - float(k.get("t") or 0) < 60:
            return
        state.put("ad_kick", {"t": time.time(), "why": str(why)[:300]})
    except Exception:
        pass


def kick_due():
    k = state.get("ad_kick") or {}
    t = float(k.get("t") or 0)
    if not t or not state.get("ad_on", True) or state.get("paused"):
        return False
    if t <= float(state.get("ad_kick_done") or 0):
        return False
    if time.time() - t < 180 or time.time() - float(state.get("ad_kick_run") or 0) < KICK_GAP:
        return False
    d = state.get("ad_kick_day") or {}
    today = str(datetime.date.today())
    return d.get("d") != today or d.get("n", 0) < KICK_MAX_DAY


def _stale_locks(max_age=300):
    """Git ki atki lock (index.lock 'Another git process seems to be running') - 5 min se purani = mara hua process."""
    import pathlib
    out = []
    roots = [pathlib.Path(DATA) / "site_repo", pathlib.Path(DATA).parent, pathlib.Path(DATA)]
    for r in roots:
        g = r / ".git"
        if not g.exists():
            continue
        for f in list(g.glob("*.lock")) + list(g.glob("refs/**/*.lock")):
            try:
                if time.time() - f.stat().st_mtime > max_age:
                    f.unlink()
                    out.append(f"{r.name}/.git/{f.name}")
            except Exception:
                pass
    return out


def heal(err):
    """Galti ka text -> jaane-pehchaane surakshit ilaaj. Lautata hai: kya kiya (list)."""
    e = str(err or "").lower()
    done = []
    try:
        if "lock" in e or "another git process" in e or "git" in e:
            L = _stale_locks()
            if L:
                done.append("atki git lock hatayi (" + ", ".join(L[:3]) + ")")
        if "no such file or directory" in e and "/data/" in e:
            import re as _re
            m = _re.search(r"'(/home/[^']+)'", str(err))
            if m:
                import pathlib
                pth = pathlib.Path(m.group(1))
                if str(pth).startswith(str(DATA)):
                    (pth if not pth.suffix else pth.parent).mkdir(parents=True, exist_ok=True)
                    done.append(f"gayab folder banaya ({pth.parent.name})")
        if "changes in working directory" in e or "would be overwritten" in e or "unstaged changes" in e:
            from . import website
            try:
                website._git("stash", "-q", timeout=60)
                done.append("website repo ki adhuri state alag rakhi (git stash)")
            except Exception:
                pass
        if "no space left" in e or "disk" in e and "full" in e:
            from . import studio
            n = studio.cleanup(days=1)
            done.append(f"disk bhari thi - {n} purane render mitaye")
        if "daily.py" in e or "seen_news" in e or "alerts.json" in e:
            from . import website
            if website.alerts_repair():                 # v3.9.7: asli jad (alerts.json mein bool)
                done.append("website alert file (alerts.json) saaf ki")
            r = website.site396_apply() or website.site397_apply()
            if r:
                done.append("website roz-report ka crash sudhaar lagaya")
        if "raqm" in e:
            from . import raqmsafe
            raqmsafe.install()
            done.append("font engine surakshit mode (raqmsafe) chalu")
        # ffmpeg/prepare: pipeline.slot_doctor har 5 min khaali slot khud dobara banata hai (v3.9.5) - yahan dohra nahi
    except Exception as ex:
        log(f"autodoctor heal: {ex}")
    return done


def kick_run():
    """Turant-daur: heal(galti) + chhoti jaanch. Sirf kuch theek kiya/naya ho to khabar."""
    k = state.get("ad_kick") or {}
    state.put("ad_kick_run", time.time())
    state.put("ad_kick_done", float(k.get("t") or time.time()))
    today = str(datetime.date.today())
    d = state.get("ad_kick_day") or {}
    state.put("ad_kick_day", {"d": today, "n": (d.get("n", 0) if d.get("d") == today else 0) + 1})
    h = heal(k.get("why", ""))
    r = run(quiet=True)
    if h:
        head = "🩺⚡ AUTO-DOCTOR (galti aate hi khud chala): " + (k.get("why", "")[:90].replace("\n", " ")) + "\n🔧 " + "\n🔧 ".join(h)
        return head + ("\n\n" + r if r else "")
    return r


QUICK_EVERY = 2 * 3600       # v3.4.42 (owner 23 Nov: 'kabhi bhi kuch galat ho khud turant theek kare'): roz ki badi jaanch ke alawa


def due_quick(now=None):
    """Har 2 ghante chhoti khud-jaanch + khud-sudhaar (raat 23-06 bhi chalti hai, par khabar sirf naya ho to)."""
    return state.get("ad_on", True) and time.time() - float(state.get("ad_quick_at") or 0) > QUICK_EVERY and not state.get("paused")


def due(now=None):
    now = now or datetime.datetime.now(IST)
    return now.strftime("%H:%M") >= HHMM and state.get("ad_day") != str(now.date()) and state.get("ad_on", True)


def on_text(tl, run_bg):
    if tl in ("auto doctor", "autodoctor", "khud jaanch", "self audit", "auto audit"):
        tg.say("🩺 Har hissa jaanch raha hoon, jo surakshit ho khud theek karunga (2-5 min)...")
        return run_bg(lambda: tg.say(run(manual=True) or "✅ Sab theek."))
    if tl in ("auto doctor band", "auto doctor chalu"):
        state.put("ad_on", tl.endswith("chalu"))
        return tg.say("🩺 Roz 05:40 ka auto-doctor: " + ("CHALU" if tl.endswith("chalu") else "BAND"))
    return None

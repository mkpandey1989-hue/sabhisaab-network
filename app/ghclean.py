"""v3.9.12 (owner 14 Dec: "GitHub par faltu kuch na rahe"): sabhisaab-network ki purani branch saaf - sirf owner ke button par.
Har branch pehle tag 'archive/<naam>' ban jaati hai (kabhi bhi wapas), phir branch hatti. main, default aur claude/v348
(AI_START/PENDING/vm-bots README link karte hain) KABHI nahi."""
import os
import time

import requests

from . import state, tg
from .log import log

REPO = "mkpandey1989-hue/sabhisaab-network"
KEEP = {"main", "master", "claude/v348", "gh-pages"}


def _h():
    return {"Authorization": f"Bearer {os.environ.get('GITHUB_TOKEN', '')}", "Accept": "application/vnd.github+json"}


def candidates():
    r = requests.get(f"https://api.github.com/repos/{REPO}", headers=_h(), timeout=20).json()
    keep = set(KEEP) | {r.get("default_branch") or "main"}
    out, page = [], 1
    while page < 6:
        b = requests.get(f"https://api.github.com/repos/{REPO}/branches", params={"per_page": 100, "page": page}, headers=_h(), timeout=20).json()
        if not isinstance(b, list) or not b:
            break
        out += [(x["name"], x["commit"]["sha"]) for x in b if x.get("name") not in keep]
        page += 1
    return out


def ask():
    if not os.environ.get("GITHUB_TOKEN"):
        return tg.say("🔑 GitHub token nahi - saaf nahi kar sakta.")
    try:
        c = candidates()
    except Exception as e:
        return tg.say(f"GitHub se branch list nahi mili: {str(e)[:150]}")
    if not c:
        return tg.say("✅ GitHub saaf hai - main / claude/v348 ke alawa koi purani branch nahi.")
    state.put("ghclean_list", [n for n, _ in c])
    state.put("ghclean_at", time.time())
    return tg.say("🧹 GITHUB SAAF (sabhisaab-network) - ye %d purani branch hatengi:\n• %s\n\nHar ek pehle tag 'archive/<naam>' banegi (kabhi bhi wapas). "
                  "main + claude/v348 KABHI nahi. Karun?" % (len(c), "\n• ".join(n for n, _ in c)),
                  tg.inline([[("✅ Haan, tag banakar hatao", "ghc:go"), ("❌ Nahi", "ghc:no")]]))


def go():
    names = state.get("ghclean_list") or []
    if not names or time.time() - float(state.get("ghclean_at") or 0) > 900:
        return tg.say("⌛ Suchi purani ho gayi - 'github saaf' phir likho.")
    state.put("ghclean_list", [])
    cur = dict(candidates())
    done, bad = [], []
    for n in names:
        sha = cur.get(n)
        if not sha or n in KEEP:
            continue
        tag = "archive/" + n.replace("/", "-")
        try:
            r = requests.post(f"https://api.github.com/repos/{REPO}/git/refs", headers=_h(), timeout=20,
                              json={"ref": f"refs/tags/{tag}", "sha": sha})
            if r.status_code not in (201, 422):           # 422 = tag pehle se
                bad.append(f"{n} (tag {r.status_code})")
                continue
            d = requests.delete(f"https://api.github.com/repos/{REPO}/git/refs/heads/{n}", headers=_h(), timeout=20)
            (done if d.status_code == 204 else bad).append(n if d.status_code == 204 else f"{n} ({d.status_code})")
        except Exception as e:
            bad.append(f"{n} ({str(e)[:40]})")
    log(f"ghclean: hati {done} | ruki {bad}")
    return tg.say("🧹 GitHub saaf: %d branch hati (tag archive/* mein surakshit)%s" % (len(done), ("\n⚠ nahi hui: " + ", ".join(bad)) if bad else ""))

"""v3.9.11: VM par IPv6 ka raasta nahi -> ntfy.sh (aur kuch aur) "[Errno 101] Network is unreachable" (15 din mein 17,922 baar).
Agar is machine se IPv6 bahar nahi jaata to requests/urllib3 sirf IPv4 use kare. IPv6 chalta ho to kuch nahi badalta.
Ek baar (import par) - sasta, surakshit, wapas lene layak (SN_IPV6=1 env = band)."""
import os
import socket

_DONE = {"v4": None}


def ipv6_ok():
    try:
        s = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM)
        try:
            s.settimeout(1)
            s.connect(("2606:4700:4700::1111", 53))      # UDP connect = packet nahi jaata, sirf raasta dekhta hai
            return True
        finally:
            s.close()
    except Exception:
        return False


def install():
    if _DONE["v4"] is not None:
        return _DONE["v4"]
    if os.environ.get("SN_IPV6") == "1" or ipv6_ok():
        _DONE["v4"] = False
        return False
    try:
        import urllib3.util.connection as uc
        uc.allowed_gai_family = lambda: socket.AF_INET
        _DONE["v4"] = True
    except Exception:
        _DONE["v4"] = False
    return _DONE["v4"]

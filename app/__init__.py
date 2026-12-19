"""Sabhisaab Network bot."""
try:                                   # v3.9.11: VM par IPv6 raasta nahi -> sirf IPv4 (ntfy 17,922 galti/15 din)
    from . import netfix as _nf
    _nf.install()
except Exception:
    pass
try:                                   # v3.9.6: raqm_layout() failed se video kabhi na ruke
    from . import raqmsafe as _rs
    _rs.install()
except Exception:
    pass

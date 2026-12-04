"""Shadow speed on a sphere and on a north-pole disc from the 1973 Jun 30 track, and what Concorde 001 needed on each.

Run: python3 speeds.py
"""
import json
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parent
R_E = 6371.0                       # km, distances on both maps
V_C = 544.0                        # m/s held by Concorde 001 (Beckman et al., 1973)
V_CK = V_C * 3.6                   # km/h
MACH_FLOWN = 2.05                  # Beckman et al. (1973)
T_TOT = 74.0                       # min of totality measured (Beckman et al., 1973)
LPA, FLY, ATAR = (27.93, -15.39), (12.13, 15.03), (20.52, -13.05)   # Las Palmas, Fort-Lamy, Atar

_C = {}


def data():
    """Track from besselian_track.py, with distances measured on each map."""
    if _C:
        return _C
    d = json.loads((D / "concorde1973_besselian.json").read_text())
    t, lat, lon, rad = d["t"], *(np.array(d[k]) for k in ("lat", "lon", "rad"))
    p, l = np.radians(lat), np.radians(lon)
    u = np.c_[np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)]
    sg = np.r_[0, np.cumsum(R_E * np.arccos(np.clip((u[:-1] * u[1:]).sum(1), -1, 1)))]   # sphere: great circle
    rho = np.radians(90 - lat) * R_E                                                     # disc: rho = R (pi/2 - phi)
    X, Y = rho * np.sin(l), rho * np.cos(l)
    sf = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]
    vg, vf = np.diff(sg) * 180, np.diff(sf) * 180                                        # km/h over 20 s steps
    j = int(np.argmin(vg))
    a, b = t.index("1973-06-30T10:53:00"), t.index("1973-06-30T12:07:00")
    ia, ib = (np.interp(x, sg, np.arange(len(sg))) for x in (sg[a] + rad[a], sg[b] - rad[b]))
    leg_g = sg[b] - rad[b] - sg[a] - rad[a]
    leg_f = np.interp(ib, np.arange(len(sf)), sf) - np.interp(ia, np.arange(len(sf)), sf)
    _C.update(t=t, lat=lat, lon=lon, rad=rad, X=X, Y=Y, sg=sg, sf=sf, vg=vg, vf=vf, j=j, rj=rad[j],
              i0=a, ib=b, ratio=leg_f / leg_g)
    return _C


def main():
    c = data()
    j, D_ = c["j"], 2 * c["rj"]
    vg, vf = c["vg"][j], c["vf"][j]
    per = V_C / MACH_FLOWN
    vd = V_C * c["ratio"]
    print(f"Slowest shadow point: {c['t'][j]} UT, {c['lat'][j]:.4f} N, {c['lon'][j]:.4f} E; umbra width D = {D_:.1f} km")
    print(f"  next point:         {c['t'][j + 1]} UT, {c['lat'][j + 1]:.4f} N, {c['lon'][j + 1]:.4f} E")
    print(f"Distance in 20 s:     sphere {c['sg'][j + 1] - c['sg'][j]:.3f} km   disc {c['sf'][j + 1] - c['sf'][j]:.3f} km")
    print(f"Shadow over ground:   sphere {vg:,.1f} km/h   disc {vf:,.1f} km/h")
    print(f"Faster than Concorde: sphere {vg - V_CK:,.1f} km/h   disc {vf - V_CK:,.1f} km/h")
    print(f"Totality on ground:   sphere {D_ / vg * 60:.2f} min   disc {D_ / vf * 60:.2f} min   (published 7 min 04 s)")
    print(f"Totality at 544 m/s:  sphere {D_ / (vg - V_CK) * 60:.1f} min   disc {D_ / (vf - V_CK) * 60:.1f} min   (measured {T_TOT:.0f} min)")
    print(f"74 min leg:           sphere {V_C * T_TOT * 60 / 1000:,.0f} km   disc {V_C * T_TOT * 60 / 1000 * c['ratio']:,.0f} km   (disc / sphere {c['ratio']:.4f})")
    print(f"Speed for that leg:   sphere {V_C:.0f} m/s   disc {vd:.1f} m/s   (x{vd / V_C:.3f})")
    print(f"Mach (544 m/s = Mach 2.05, so {per:.1f} m/s per Mach):")
    print(f"  keep pace:          sphere {vg / 3.6 / per:.2f}   disc {vf / 3.6 / per:.2f}")
    print(f"  fly the 74 min leg: sphere {V_C / per:.2f}   disc {vd / per:.2f}")


if __name__ == "__main__":
    main()

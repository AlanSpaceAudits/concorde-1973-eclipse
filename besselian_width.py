"""Umbral path width at greatest eclipse from published Besselian elements (Earth radii and angles only)."""
import json, math
import numpy as np
from scipy.optimize import brentq, minimize_scalar, fsolve
A_KM, BA = 6378.137, 0.99664719          # WGS84 equatorial radius; polar/equatorial ratio
def poly(c, t): return sum(v * t ** i for i, v in enumerate(c))
def fp(E, t, lat, lon):
    d, mu = math.radians(poly(E["d"], t)), poly(E["mu"], t)
    H = math.radians(mu + lon - 0.00417807 * E["dT"])
    u = math.atan(BA * math.tan(math.radians(lat)))
    rs, rc = BA * math.sin(u), math.cos(u)                    # rho sin phi', rho cos phi'
    xi = rc * math.sin(H)
    eta = rs * math.cos(d) - rc * math.cos(H) * math.sin(d)
    zeta = rs * math.sin(d) + rc * math.cos(H) * math.cos(d)
    return xi, eta, zeta
def miss(E, t, lat, lon):                                     # distance from axis minus umbra radius (Earth radii)
    xi, eta, zeta = fp(E, t, lat, lon)
    L2 = poly(E["l2"], t) - zeta * E["tanf2"]
    return math.hypot(poly(E["x"], t) - xi, poly(E["y"], t) - eta) - abs(L2)
def central(E, t, g):
    f = lambda p: [poly(E["x"], t) - fp(E, t, *p)[0], poly(E["y"], t) - fp(E, t, *p)[1]]
    return fsolve(f, g, xtol=1e-12)
def dest(lat, lon, brg, s):                                   # great-circle step of s km (sphere, mean radius) for the probe line
    R = 6371.0; p, l, b, k = map(math.radians, (lat, lon, brg, 0)) ; dd = s / R
    p2 = math.asin(math.sin(p) * math.cos(dd) + math.cos(p) * math.sin(dd) * math.cos(b))
    return math.degrees(p2), math.degrees(l + math.atan2(math.sin(b) * math.sin(dd) * math.cos(p), math.cos(dd) - math.sin(p) * math.sin(p2)))
def width(E):
    tg = minimize_scalar(lambda t: math.hypot(poly(E["x"], t), poly(E["y"], t)), bounds=(-3, 3), method="bounded").x
    c0 = central(E, tg, [E["lat"], E["lon"]])
    c1 = central(E, tg + 0.01, c0)
    p0, p1 = map(math.radians, c0[:1].tolist() + c1[:1].tolist()); dl = math.radians(c1[1] - c0[1])
    brg = math.degrees(math.atan2(math.sin(dl) * math.cos(p1), math.cos(p0) * math.sin(p1) - math.sin(p0) * math.cos(p1) * math.cos(dl)))
    def inside_at(s, side):
        la, lo = dest(c0[0], c0[1], brg + 90 * side, s)
        return minimize_scalar(lambda t: miss(E, t, la, lo), bounds=(tg - 0.3, tg + 0.3), method="bounded").fun
    ends = [brentq(lambda s: inside_at(s, sd), 0.1, 600) for sd in (1, -1)]
    return sum(ends), c0
if __name__ == "__main__":
  for n, E in json.load(open(__import__("pathlib").Path(__file__).with_name("besselian_elements.json"))).items():
    w, c0 = width(E)
    print(f"{n}  computed {w:6.1f} km  published {E['w']:6.1f} km  diff {w - E['w']:+5.1f} km ({100 * (w - E['w']) / E['w']:+.2f}%)   central {c0[0]:.2f}, {c0[1]:.2f}")

"""Central line and umbral half-width every 20 s, 10:30 to 12:30 UT, from Espenak's 1973 Jun 30 Besselian elements."""
import json, math
from pathlib import Path
from scipy.optimize import brentq, minimize_scalar
import besselian_width as b

D = Path(__file__).resolve().parent
E = json.loads((D / "besselian_elements.json").read_text())["1973 Jun 30"]
T0_TD = 12.0                                   # t0 = 12:00:00 TD


def t_of(ut_h):
    return ut_h + E["dT"] / 3600 - T0_TD


def halfwidths(t, c0, c1):
    p0, p1 = math.radians(c0[0]), math.radians(c1[0])
    dl = math.radians(c1[1] - c0[1])
    brg = math.degrees(math.atan2(math.sin(dl) * math.cos(p1), math.cos(p0) * math.sin(p1) - math.sin(p0) * math.cos(p1) * math.cos(dl)))

    def inside_at(s, side):
        la, lo = b.dest(c0[0], c0[1], brg + 90 * side, s)
        return minimize_scalar(lambda tt: b.miss(E, tt, la, lo), bounds=(t - 0.3, t + 0.3), method="bounded").fun
    return [brentq(lambda s: inside_at(s, sd), 0.1, 600) for sd in (1, -1)]


out = dict(t=[], lat=[], lon=[], rad=[])
guess = [20.0, -15.0]
for k in range(0, 361):
    ut = 10.5 + k * 20 / 3600
    t = t_of(ut)
    c0 = b.central(E, t, guess)
    c1 = b.central(E, t + 0.005, c0)
    guess = c0
    hw = halfwidths(t, c0, c1)
    hh, rem = divmod(round(ut * 3600), 3600)
    out["t"].append(f"1973-06-30T{hh:02d}:{rem // 60:02d}:{rem % 60:02d}")
    out["lat"].append(float(c0[0])); out["lon"].append(float(c0[1])); out["rad"].append(sum(hw) / 2)

(D / "concorde1973_besselian.json").write_text(json.dumps(out))
j = min(range(len(out["t"])), key=lambda i: abs(out["lat"][i] - 19.1) + abs(out["lon"][i] - 4.6))
print(len(out["t"]), out["t"][0], out["t"][-1], "rad range", min(out["rad"]), max(out["rad"]))

"""KML of the 1973 Jun 30 shadow track from Espenak's Besselian elements: track, totality leg, umbra outlines, contacts, sites, parallels."""
import math
import numpy as np
import speeds as doc

c = doc.data()
t, lat, lon, rad = c["t"], c["lat"], c["lon"], c["rad"]
i0, ib, j = c["i0"], c["ib"], c["j"]
B = "Beckman et al. (1973), Nature 246, 72-74"
ESP = "Espenak, Total Solar Eclipse of 1973 Jun 30 (EclipseWise), Besselian elements"


def ls(idx):
    return " ".join(f"{lon[i]:.5f},{lat[i]:.5f},0" for i in idx)


def circle(la, lo, r_km, n=72):
    p1, l1, d = math.radians(la), math.radians(lo), r_km / 6371.0
    out = []
    for k in range(n + 1):
        b = 2 * math.pi * k / n
        p2 = math.asin(math.sin(p1) * math.cos(d) + math.cos(p1) * math.sin(d) * math.cos(b))
        l2 = l1 + math.atan2(math.sin(b) * math.sin(d) * math.cos(p1), math.cos(d) - math.sin(p1) * math.sin(p2))
        out.append(f"{math.degrees(l2):.5f},{math.degrees(p2):.5f},0")
    return " ".join(out)


def pm(name, desc, geom, style, when=None):
    ts = f"<TimeStamp><when>{when}Z</when></TimeStamp>" if when else ""
    return f"<Placemark><name>{name}</name><description><![CDATA[{desc}]]></description>{ts}<styleUrl>#{style}</styleUrl>{geom}</Placemark>\n"


def pt(la, lo):
    return f"<Point><coordinates>{lo:.5f},{la:.5f},0</coordinates></Point>"


def line(s):
    return f"<LineString><tessellate>1</tessellate><coordinates>{s}</coordinates></LineString>"


def edge(s):
    return float(np.interp(s, c["sg"], lat)), float(np.interp(s, c["sg"], lon))


ent, ext = edge(c["sg"][i0] + rad[i0]), edge(c["sg"][ib] - rad[ib])
o = ['<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document>',
     "<name>Concorde 001 eclipse flight, 30 June 1973</name>",
     f"<description>Umbra centre track from {ESP}, on WGS84, 20 s steps. Concorde in totality 10:53 to 12:07 UT (74 min, {B}).</description>"]
for sid, col, w in (("track", "ff28c4ff", 3), ("tot", "ffff8c46", 6), ("trop", "ff40e0ff", 2), ("eq", "ffffffff", 2)):
    o.append(f'<Style id="{sid}"><LineStyle><color>{col}</color><width>{w}</width></LineStyle></Style>')
o.append('<Style id="umb"><LineStyle><color>ff28c4ff</color><width>1.5</width></LineStyle><PolyStyle><color>55000000</color></PolyStyle></Style>')
o.append('<Style id="site"><IconStyle><scale>1.1</scale><Icon><href>http://maps.google.com/mapfiles/kml/paddle/wht-circle.png</href></Icon></IconStyle></Style>')
o.append('<Style id="key"><IconStyle><scale>1.2</scale><Icon><href>http://maps.google.com/mapfiles/kml/paddle/red-stars.png</href></Icon></IconStyle></Style>')
o.append('<Style id="plane"><IconStyle><scale>1.3</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/airports.png</href></Icon></IconStyle></Style>')
o.append("<Folder><name>Shadow</name>")
o.append(pm("Umbra centre track, 10:30 to 12:30 UT", f"From {ESP}, on WGS84, 20 s steps.", line(ls(range(len(t)))), "track"))
o.append(pm("Concorde in totality, 10:53 to 12:07 UT (74 min)",
            f"Umbra centre from {lat[i0]:.1f}°N to {lat[ib]:.1f}°N. Inside the tropics the whole time.<br>"
            f"Sphere leg 2,415 km at 544 m/s. Disc leg {2415 * c['ratio']:,.0f} km (x{c['ratio']:.3f}), needs {doc.V_C * c['ratio']:.0f} m/s.<br>{B}.",
            line(ls(range(i0, ib + 1))), "tot"))
o.append("<Folder><name>Umbra outline every 10 min</name>")
for i in range(i0, ib + 1, 30):
    o.append(pm(f"Umbra {t[i][11:16]} UT", f"Umbra width {2 * rad[i]:.0f} km. Centre {lat[i]:.2f}°N, {lon[i]:.2f}°E.",
                f"<Polygon><outerBoundaryIs><LinearRing><coordinates>{circle(lat[i], lon[i], rad[i])}</coordinates></LinearRing></outerBoundaryIs></Polygon>", "umb"))
o.append("</Folder>")
o.append(pm(f"Slowest shadow point, {t[j][11:19]} UT",
            f"{lat[j]:.2f}°N, {lon[j]:.2f}°E. Shadow over the ground: sphere {c['vg'][j]:,.0f} km/h, disc {c['vf'][j]:,.0f} km/h. Concorde 1,958 km/h (544 m/s).<br>"
            f"Totality in the {2 * c['rj']:.0f} km umbra: sphere {2 * c['rj'] / (c['vg'][j] - doc.V_CK) * 60:.0f} min (measured 74), disc {2 * c['rj'] / (c['vf'][j] - doc.V_CK) * 60:.0f} min.",
            pt(lat[j], lon[j]), "key"))
o.append(pm("Umbra centre at second contact, 10:53 UT", "Umbra centre when Concorde enters totality (time from the 1973 film).", pt(lat[i0], lon[i0]), "key"))
o.append(pm("Umbra centre at third contact, 12:07 UT", f"Umbra centre when Concorde leaves totality, 74 min later ({B}).", pt(lat[ib], lon[ib]), "key"))
o.append(pm("Concorde enters totality, 10:53 UT", f"Second contact. {ent[0]:.2f}°N, {abs(ent[1]):.2f}°W, front edge of the umbra, over Mauritania.", pt(*ent), "plane", "1973-06-30T10:53:00"))
o.append(pm("Concorde exits totality, 12:07 UT", f"Third contact, 74 min later. {ext[0]:.2f}°N, {ext[1]:.2f}°E, back edge of the umbra, over Chad.", pt(*ext), "plane", "1973-06-30T12:07:00"))
o.append("</Folder><Folder><name>Sites</name>")
for (la, lo), nm, d in ((doc.LPA, "Las Palmas", "Take-off, 10:08 UT. North of the Tropic of Cancer."),
                        (doc.ATAR, "Atar (ground site)", "Ground observing site, Mauritania."),
                        (doc.FLY, "Fort-Lamy (N'Djamena)", "Landing. Still in the northern tropics.")):
    o.append(pm(nm, d, pt(la, lo), "site"))
o.append("</Folder><Folder><name>Reference parallels</name>")
for la, nm, st in ((23.44, "Tropic of Cancer, 23.44°N", "trop"), (0, "Equator", "eq"), (-23.44, "Tropic of Capricorn, 23.44°S", "trop")):
    o.append(pm(nm, "", line(" ".join(f"{lo},{la},0" for lo in range(-40, 61, 2))), st))
o.append("</Folder></Document></kml>")
(doc.D / "Concorde 001 eclipse flight 1973.kml").write_text("\n".join(o))
print(ent, ext)

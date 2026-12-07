# Racing the Moon's Shadow: Concorde 001 and the eclipse of 30 June 1973

Data and scripts behind the video *Racing the Moon's Shadow*. On 30 June 1973 Concorde 001 flew inside the Moon's shadow over Africa for 74 minutes at Mach 2.05 (544 m/s). This repository puts the same shadow track on two maps, a sphere and a flat disc centred on the north pole, and works out the speed the aircraft needs on each.

Aether Cosmology Research Group.

## What it shows

The latitudes, longitudes and times of the shadow are the same on both maps. Only the distance between two positions changes, so each map gets its own shadow speed.

| | Sphere | Flat disc | Published / measured |
|---|---|---|---|
| Slowest shadow point | 19.06°N, 11:35:20 UT | same | 19.2°N, 11:34 UT (greatest duration) |
| Umbra width there | 257.5 km | same | 256.6 km |
| Shadow over the ground | 2,169.5 km/h | 2,803.6 km/h | |
| Totality on the ground | 7 min 07 s | 5 min 31 s | 7 min 04 s |
| Totality for Concorde at 544 m/s | 73 min | 18 min | 74 min (measured) |
| Speed for the 74 min leg | 544 m/s (Mach 2.05) | 703 m/s (Mach 2.65) | 544 m/s, Mach 2.05 |
| Mach to keep pace with the shadow | 2.27 | 2.93 | |

Concorde limits: certified cruise limit Mach 2.04 (Heritage Concorde); fastest any Concorde flew, Mach 2.23 in March 1974 (Duxford Aviation Society).

## Method

1. **Shadow track.** `besselian_track.py` takes Fred Espenak's published Besselian elements for the eclipse (x, y, d, μ, l2, tan f2, ΔT) and finds, every 20 s from 10:30 to 12:30 UT, the point where the shadow axis meets the WGS84 ellipsoid, and the umbra width across the path there. The elements are angles and lengths in Earth radii. No Sun or Moon distances are used.
2. **Shadow width.** `besselian_width.py` gives the path width at greatest eclipse from the same elements: the umbra radius on the ground is L2′ = l2 − ζ tan f2, and a ground point is in totality while its distance from the shadow axis is less than |L2′| (Meeus, 1989). Checked on 11 total eclipses with the Sun from 17° to 90° up: within 0.7% of the published width each time.
3. **Distance on each map.**
   - Sphere: great-circle distance, R = 6,371 km.
   - Disc: ρ = R (π/2 − φ), X = ρ sin λ, Y = ρ cos λ, distance √(ΔX² + ΔY²).
4. **Speed.** Distance between two positions 20 s apart, ÷ 20 s.
5. **Time in totality.** On the ground, T = D ÷ v_shadow. In the aircraft, T = D ÷ (v_shadow − v_plane).
6. **Mach.** Speeds are turned into Mach with the flight's own ratio: 544 m/s at Mach 2.05, so 265.4 m/s per Mach.

## Follow-up

[`followup/concorde_followup_questions_and_evidence.html`](followup/concorde_followup_questions_and_evidence.html): answers to questions raised about the video. The shadow's speed along the path, Mach against ground speed, where a quoted "650" figure comes from, independent ground contact timings at Atar, Mauritania (Mori & Ganeko, 1975) reproduced from the same elements to 1 to 3 s, and the Earth-radius test. [View it online](https://htmlpreview.github.io/?https://github.com/AlanSpaceAudits/concorde-1973-eclipse/blob/main/followup/concorde_followup_questions_and_evidence.html).

## Files

| File | What it is |
|---|---|
| `besselian_elements.json` | Besselian elements, published path width and greatest-eclipse point for 1973 Jun 30 and 10 other total eclipses, copied from Espenak's EclipseWise pages |
| `besselian_width.py` | Path width at greatest eclipse from the elements, against the published width (`python3 besselian_width.py`) |
| `besselian_track.py` | Builds `concorde1973_besselian.json`: shadow centre and umbra half-width every 20 s |
| `concorde1973_besselian.json` | The track: time (UT), latitude, longitude, umbra half-width (km) |
| `speeds.py` | Shadow speed, totality times, legs and Mach on each map (`python3 speeds.py`) |
| `kml.py`, `Concorde 001 eclipse flight 1973.kml` | Google Earth file: track, totality leg, umbra outlines every 10 min, Concorde's entry and exit points, slowest shadow point, sites, tropics and equator |

Needs Python 3 with numpy and scipy.

## Credits

The Besselian elements, published widths and greatest-eclipse data are Fred Espenak's (EclipseWise). All credit for them belongs to him. Flight data is from Beckman et al. (1973).

## Sources

- Beckman, J., Begot, J., Charvin, P., Hall, D., Lena, P., Soufflot, A., Liebenberg, D., & Wraight, P. (1973). Eclipse flight of Concorde 001. Nature, 246, 72-74.
- Duxford Aviation Society. (n.d.). BAC/Aerospatiale Concorde 101 (1971). British Airliner Collection. https://www.britairliners.org/airliner/concorde-101-1921/
- Espenak, F. (n.d.). Total solar eclipse of 1973 Jun 30. EclipseWise. https://eclipsewise.com/solar/SEprime/1901-2000/SE1973Jun30Tprime.html (and the pages for the other ten eclipses in `besselian_elements.json`)
- Heritage Concorde. (n.d.). Airframe performance. https://www.heritageconcorde.com/airframe-performance
- Mori, T., & Ganeko, Y. (1975). Observation of the 1973 solar eclipse in Mauritania. Report of Hydrographic Researches, 11, 43-52. https://www1.kaiho.mlit.go.jp/kenkyu/report/rhr11/rhr11-03.pdf
- Meeus, J. (1989). Elements of solar eclipses 1951-2200. Richmond, VA: Willmann-Bell.
- National Imagery and Mapping Agency. (2000). Department of Defense World Geodetic System 1984 (NIMA TR8350.2, 3rd ed.).
- Snyder, J. P. (1987). Map projections: A working manual (U.S. Geological Survey Professional Paper 1395). Washington, DC: U.S. Government Printing Office.

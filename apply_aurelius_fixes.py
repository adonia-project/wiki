"""Aurelius system habitability/equilibrium retcon (2026-10-12).

Applies the Quetzal mass/orbit retcon + Kepler harmonization across the
13 Aurelius-system articles. Assertions guard every replacement.

Physics basis (do not revert):
- Adonia: 1.00 AU by definition, year 371.25 d. Kepler in Adonia-year units: P^2 = a^3.
- Quetzal: 297.0 d period (exact 5:4 resonance, 1485-d synodic, Feb 31st canon)
  -> a = 0.8^(2/3) = 0.862 AU. Conjunction distance 0.14 AU.
- Canon target: peak tide 3.5x lunar (stated in Adonia article).
  tide ratio = M_Q / (0.14 AU)^3 vs Moon 0.0123 M / (0.00257 AU)^3
  -> M_Q = 3.5 * 724.8 * 0.002744 = 7.0 M_Adonia.
- Old canon (420 M at 0.89 AU, sep 0.11-0.16 AU) = 1.6 mutual Hill radii
  (ejection) and 141-435x lunar tides (sterilizing). Untenable.
"""
import io, os, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ART = r"B:\02_GIT CONNECTED\wiki\articles"
OTHER = os.path.join(ART, "Other")
REGIONS = os.path.join(ART, "Regions")

def read(p):
    return open(p, encoding="utf-8-sig").read()

def write(p, t):
    open(p, "w", encoding="utf-8", newline="\n").write(t)

def rep(t, old, new, count=1, label=""):
    n = t.count(old)
    assert n == count, f"FAIL [{label}]: expected {count}x, found {n}x: {old[:70]!r}"
    return t.replace(old, new)

report = []

# ---------------------------------------------------------------- Tartessos
# local was stale (BOM diff); sync live pull verbatim, no content change
write(os.path.join(OTHER, "Tartessos.mediawiki"), read(os.path.join(ART, "Aurelius_Tartessos.mediawiki")))
report.append("Tartessos: synced live->local (no content change)")

# ---------------------------------------------------------------- Adonia
ad = read(os.path.join(ART, "Aurelius_Adonia.mediawiki"))  # live pull (local stale, 23k vs 27.7k)
ad = rep(ad, "| mean_orbit_radius = 1.05 AU", "| mean_orbit_radius = 1.00 AU", 1, "Adonia a")
ad = rep(ad, "0.89 AU", "0.86 AU", 2, "Adonia Quetzal dist")
ad = rep(ad, "its 4:1 orbital resonance", "its 5:4 orbital resonance", 1, "Adonia lead resonance")
ad = rep(ad, "a near-perfect 4:1 resonance", "a precise 5:4 resonance", 1, "Adonia influence resonance")
ad = rep(ad, "Solving for this ratio confirms a 4:1 resonance", "Solving for this ratio confirms the 5:4 resonance", 1, "Adonia math resonance")
ad = rep(ad, "a mean distance of roughly 0.16 AU", "a mean distance of roughly 0.14 AU", 1, "Adonia sep")
ad = rep(ad, "conjunction distance (0.16 AU)", "conjunction distance (0.14 AU)", 1, "Adonia delta-r")
ad = rep(ad, "the mass of Quetzal (420 <math>M_{Earth}</math>)", "the mass of Quetzal (7.0 <math>M_{Adonia}</math>)", 1, "Adonia M_Q")
ad = rep(ad, "Solarus", "Aurelius", 5, "Adonia Solarus")
ad = rep(ad, "Mariana Trench", "Fukami Trench", 1, "Adonia trench")
ad = rep(ad, " [Image of tidal forces diagram]", "", 1, "Adonia placeholder1")
import re as _re
ad, _n = _re.subn(r"\r?\n+Image of hydrothermal vents\r?\n+", "\n\n", ad)
assert _n == 1, f"FAIL [Adonia placeholder2]: {_n}x"
ad = rep(ad, "singing tectonics The gravitational pull", "singing tectonics. The gravitational pull", 1, "Adonia punctuation")
write(os.path.join(REGIONS, "Adonia.mediawiki"), ad)
report.append("Adonia: 13 edits applied")

# ---------------------------------------------------------------- Quetzal
q = read(os.path.join(OTHER, "Quetzal.mediawiki"))
q = rep(q, "| semimajor          = 0.89 AU", "| semimajor          = 0.862 AU", 1, "Q a")
q = rep(q, "| mean_radius        = 74,500 km (1.06 R_Jupiter)", "| mean_radius        = 24,000 km (3.77 R_Adonia)", 1, "Q R")
q = rep(q, "| surface_area       = 6.97×10^10 km2", "| surface_area       = 7.24×10^9 km2", 1, "Q area")
q = rep(q, "| volume             = 1.73×10^15 km3", "| volume             = 5.79×10^13 km3", 1, "Q vol")
q = rep(q, "| density            = 1.45 g/cm3", "| density            = 0.72 g/cm3", 1, "Q rho")
q = rep(q, "| mass               = 420.00 M_Adonia (2.51×10^27 kg)", "| mass               = 7.00 M_Adonia (4.19×10^25 kg)", 1, "Q M")
q = rep(q, "| surface_grav       = 30.2 m/s2", "| surface_grav       = 4.84 m/s2", 1, "Q g")
q = rep(q, "| escape_velocity    = 67.5 km/s", "| escape_velocity    = 15.3 km/s", 1, "Q vesc")
q = rep(q, "it is a massive gas giant that dominates the gravitational architecture of the inner Aurelius system. With a mass approximately 420 times that of Adonia, it is classified as a hot Jupiter due to its tight 0.89 AU orbit, which subjects the planet to extreme stellar radiation and temperatures exceeding 800 K.",
         "it is the largest and most influential body in the inner Aurelius system. With a mass approximately seven times that of Adonia and a mean radius of 3.77 Adonian radii, it is classified as a hot Neptune: a low-density gas world whose tight 0.86 AU orbit puffs its atmosphere and exposes it to intense stellar radiation.", 1, "Q lead")
q = rep(q, "through a precise 4:1 synodic resonance", "through a precise 5:4 orbital resonance", 1, "Q resonance")
q = rep(q, "Orbiting at a mere 0.89 AU from the luminous G0V star Aurelius, Quetzal is subjected to extreme thermal radiation, classifying it as a hot gas giant. This intense heat boils the atmosphere and drives violent, chaotic weather systems.",
         "Orbiting at a mere 0.86 AU from the luminous G0V star Aurelius, Quetzal receives roughly a third more stellar energy than Adonia, classifying it as a hot Neptune. Its rarefied upper atmosphere absorbs the star's intense ultraviolet flux, heating the exosphere to temperatures exceeding 1,000 K, inflating the envelope and driving violent, chaotic weather systems in the cloud decks below.", 1, "Q atmo heat")
q = rep(q, "The intense solar wind and radiation from Aurelius strike the planet's upper atmosphere with sufficient force to overcome its gravity, actively stripping away its outer layers.",
         "Because of the planet's low gravity and heat-inflated envelope, the intense stellar wind and radiation from Aurelius strike the upper atmosphere with sufficient force to overcome its hold, actively stripping away the outermost layers.", 1, "Q escape")
q = rep(q, "Models suggest that Quetzal possesses a small, extremely dense rocky core surrounded by a massive, deep ocean of liquid metallic hydrogen. With a total mass approximately 420 times that of [[Adonia]], the immense pressure and temperature at this depth create a powerful dynamo effect, generating an exceptionally strong planetary magnetic field.",
         "Models suggest that Quetzal possesses a rock-and-ice core of several Adonian masses, wrapped in a deep, supercritical ocean of water, ammonia, and methane, all beneath a thick hydrogen\u2013helium envelope. Although the envelope accounts for only about a tenth of the planet's total mass, it makes up the great majority of its volume, giving Quetzal its exceptionally low density. Convective circulation of electrically conductive material in the deep interior, coupled with the planet's rotation, drives a powerful dynamo effect, generating a strong planetary magnetic field.", 1, "Q interior")
q = rep(q, "generated by a combination of original gravitational contraction and ongoing tidal friction",
         "generated by its original gravitational contraction and the slow release of residual formation heat", 1, "Q internal heat")
q = rep(q, "Quetzal orbits the G0V star Aurelius at a mean distance of 0.89 AU, completing one full revolution every 297 local solar days. This tight orbit places the massive gas giant perilously close to the inner edge of the system's habitable zone.",
         "Quetzal orbits the G0V star Aurelius at a mean distance of 0.86 AU, completing one full revolution every 297 local solar days. This tight orbit places the gas giant just inside the inner edge of the system's habitable zone.", 1, "Q orbit")
q = rep(q, "Its gravitational influence on the inner system is profound. It enforces orbital resonances that maintain the stability of inner planets like [[Mictlán]] and [[Ciguapa]]. For [[Adonia]], Quetzal serves as both a planetary protector and a cyclic perturber.",
         "Its gravitational influence on the inner system is subtle but pervasive. Its resonant relationship with Adonia anchors a near-resonant chain that helps keep the orbits of [[Mictlán]] and [[Ciguapa]] stable and well-spaced. For [[Adonia]], Quetzal serves as a cyclic perturber whose visits, regular as clockwork, never draw close enough to threaten the turquoise world's habitability.", 1, "Q influence")
q = rep(q, "During opposition, it dominates the night sky, casting enough light to read by and creating a secondary dawn due to its highly reflective cloud decks and luminous ion tail.",
         "As an inner planet, Quetzal never strays more than about 59 degrees from Aurelius in the Adonian sky, reigning as the brilliant morning and evening star; when the geometry favors the view, its highly reflective cloud decks and luminous ion tail cast enough light to read by.", 1, "Q opposition")
q = rep(q, "Its immense gravitational well acts as a planetary shield, sweeping the orbital plane clear of debris and either deflecting or capturing comets and asteroids that would otherwise threaten Adonia and the inner terrestrial worlds.",
         "Its resonance with Adonia acts as a gravitational metronome for the terrestrial zone, keeping the inner orbits circular and well-separated, while Quetzal's own gravity keeps its immediate neighborhood clear of debris. The heavy work of planetary shielding\u2014deflecting or capturing comets arriving from the outer debris fields\u2014falls to the far more massive giants [[Amatista]] and [[Alcázar]], leaving Quetzal free to serve as the inner system's clock.", 1, "Q shield")
write(os.path.join(OTHER, "Quetzal.mediawiki"), q)
report.append("Quetzal: 16 edits applied")

# ---------------------------------------------------------------- minor planet period harmonization
def simple(fname, pairs, label):
    p = os.path.join(OTHER, fname)
    t = read(p)
    for old, new, cnt in pairs:
        t = rep(t, old, new, cnt, label)
    write(p, t)
    report.append(f"{fname}: {len(pairs)} edits applied")

simple("Ciguapa.mediawiki", [
    ("| orbital_period = 110.0 days", "| orbital_period = 112.0 days", 1),
    ("every 110.0 standard days", "every 112.0 standard days", 1),
], "Ciguapa")

simple("Mictlán.mediawiki", [
    ("| sidereal_rotation_period = 178.0 days (Synchronous)", "| sidereal_rotation_period = 181.0 days (Synchronous)", 1),
    ("| orbital_period = 178.0 days", "| orbital_period = 181.0 days", 1),
    ("and the hot gas giant [[Quetzal]]", "and the gas giant [[Quetzal]]", 1),
], "Mictlán")

simple("Aztlán.mediawiki", [
    ("| orbital_period = 710.0 days", "| orbital_period = 716.0 days", 1),
    ("every 710 standard days, almost exactly two Adonian years", "every 716 standard days, nearly two Adonian years", 1),
], "Aztlán")

simple("Cíbola.mediawiki", [
    ("| orbital_period = 1,120.0 days", "| orbital_period = 1,130.0 days", 1),
    ("every 1,120 standard days", "every 1,130 standard days", 1),
], "Cíbola")

simple("Amatista.mediawiki", [
    ("| orbital_period = 4,600.0 days", "| orbital_period = 4,659.0 days", 1),
    ("every 4,600 standard days (approximately 12.6 Adonian years", "every 4,659 standard days (approximately 12.6 Adonian years", 1),
], "Amatista")

simple("Alcázar.mediawiki", [
    ("| orbital_period = 14,200 days", "| orbital_period = 13,900 days", 1),
    ("every 14,200 standard days (approx. 39 Adonian years", "every 13,900 standard days (approx. 37 Adonian years", 1),
], "Alcázar")

simple("Lucero.mediawiki", [
    ("| orbital_period = 42,500 days", "| orbital_period = 40,400 days", 1),
    ("every 42,500 standard days (approximately 116 Adonian years", "every 40,400 standard days (approximately 109 Adonian years", 1),
], "Lucero")

simple("Centinela.mediawiki", [
    ("| orbital_period = 78,000 days", "| orbital_period = 78,200 days", 1),
    ("every 78,000 standard days (approximately 213 Adonian years", "every 78,200 standard days (approximately 210 Adonian years", 1),
], "Centinela")

simple("Erebo.mediawiki", [
    ("| orbital_period = 136,000 days", "| orbital_period = 139,100 days", 1),
    ("its 372-year orbit", "its 375-year orbit", 1),
], "Erebo")

# ---------------------------------------------------------------- Amatista Jupiter scrub (context-dependent)
p = os.path.join(OTHER, "Amatista.mediawiki")
t = read(p)
for line in t.splitlines():
    if "Jupiter" in line:
        print("AMATISTA JUPITER LINE:", line.strip()[:200])
t2 = t.replace("similar to Jupiter's Great Red Spot", "unmatched anywhere else in the system")
if t2 != t:
    write(p, t2)
    report.append("Amatista: Jupiter simile scrubbed")

# ---------------------------------------------------------------- report
print("\n".join(report))
print("ALL EDITS OK")

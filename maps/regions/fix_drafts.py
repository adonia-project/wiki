import re
fixes = [
    (r"B:\02_GIT CONNECTED\wiki\articles\Ishijima Prefecture.mediawiki", "1,315,901", "1,215,074", "[[Ishijima (region)|Ishijima]]", "[[Ishijima region|Ishijima]]", "2688.75"),
    (r"B:\02_GIT CONNECTED\wiki\articles\Gunma Prefecture.mediawiki", "1,939,110", "1,790,531", "[[Ishijima (region)|Ishijima]]", "[[Ishijima region|Ishijima]]", "2527.50"),
    (r"B:\02_GIT CONNECTED\wiki\articles\Other\Okazaki Prefecture.mediawiki", "1770019", "1062704", "[[Okami Region]]", "[[Urakawa region|Urakawa]]", "2871.80"),
]
for path, oldpop, newpop, oldreg, newreg, newarea in fixes:
    t = open(path, encoding="utf-8-sig").read()
    orig = t
    notes = []
    # infobox pop (plain or comma form)
    t2, k = re.subn(r"(\|\s*population_total\s*=)\s*" + re.escape(oldpop).replace("\\,", "[,]?"),
                    lambda m: f"{m.group(1)} {newpop}", t, count=1)
    if k: t, notes = t2, notes + [f"pop {oldpop}->{newpop}"]
    # region
    if oldreg in t: t = t.replace(oldreg, newreg); notes.append(f"region->{newreg}")
    # as_of
    t2, k = re.subn(r"(\|\s*population_as_of\s*=)\s*\S+", r"\g<1> 2025", t, count=1)
    if k: t, notes = t2, notes + ["as_of->2025"]
    # area
    t2, k = re.subn(r"(\|\s*area_total_km2\s*=)\s*[\d,.]+", lambda m: f"{m.group(1)} {newarea}", t, count=1)
    if k: t, notes = t2, notes + [f"area->{newarea}"]
    # body mentions of old pop (comma/plain variants)
    for form in {oldpop, f"{int(oldpop.replace(',','')):,}", oldpop.replace(",", "")}:
        if form in t and "population_total" not in form:
            lines = t.split("\n")
            for i, ln in enumerate(lines):
                if "population_total" in ln: continue
                if form in ln:
                    newpop_fmt = format(int(newpop.replace(",", "")), ",")
                    lines[i] = ln.replace(form, newpop_fmt)
            t2 = "\n".join(lines)
            if t2 != t: t = t2; notes.append(f"body x{form}")
    if t != orig:
        open(path, "w", encoding="utf-8", newline="\n").write(t)
    print(path.split("\\")[-1], "|", ", ".join(notes) or "no changes")

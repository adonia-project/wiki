import os
memdir = os.path.expandvars(r"C:\Users\Carl\.letta\agents\agent-f6a113c8-fff0-4942-9905-3d8ccc8b4250\memory")
p = os.path.join(memdir, "system", "base_country_details.md")
src = open(p, encoding="utf-8").read()
src = src.replace("""|population_estimate         = 90,217,335
|population_estimate_rank    = 10th
|population_estimate_year    = 2013
|population_census           = 90,176,221
|population_census_year      = 2015""",
"""|population_estimate         = 89,562,228
|population_estimate_rank    = 10th
|population_estimate_year    = 2026
|population_census           = 89,608,133
|population_census_year      = 2025""")
open(p, "w", encoding="utf-8").write(src)
print("base_country_details updated")

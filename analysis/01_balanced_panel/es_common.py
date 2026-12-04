import os
import pandas as pd, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FEATS = f"{ROOT}/data/inputs/05_direction_of_science/scinet_318_subfields_features.csv"
CORE = f"{ROOT}/data/inputs/manuscript_data/openalex_318_cwts_core_journals.csv"
ALLV = f"{ROOT}/data/inputs/05_direction_of_science/openalex_318_subfields_panel_2015_2026.csv"
KEYS = ["domain", "field", "subfield"]
YEARS = list(range(2015, 2026))
ZV = ["physical_deployment_paper_hw", "medium_materials_paper_hw", "medium_people_paper_hw",
      "log_wait_paper_hw", "medium_information_paper_hw"]

def load_wide(which):
    if which == "core":
        df = pd.read_csv(CORE)
        df = df.rename(columns={f"core_j_{y}": f"n_{y}" for y in YEARS})
    else:
        p = pd.read_csv(ALLV)
        w = p.pivot_table(index=KEYS, columns="year", values="works_core", aggfunc="sum").reset_index()
        w = w.rename(columns={y: f"n_{y}" for y in range(2015, 2027)})
        df = w
    f = pd.read_csv(FEATS)
    m = df.merge(f, on=KEYS, how="inner", validate="one_to_one")
    m = m[(m[[f"n_{y}" for y in YEARS]] > 0).all(axis=1)].copy()
    for c in ZV:
        m["z_" + c] = (m[c] - m[c].mean()) / m[c].std()
    for y in YEARS[1:]:
        m[f"g_{y}"] = 100 * (np.log(m[f"n_{y}"]) - np.log(m[f"n_{y-1}"]))
    m["g_pre"] = 100 * (np.log(m["n_2019"]) - np.log(m["n_2015"])) / 4
    m["g_covid"] = 100 * (np.log(m["n_2022"]) - np.log(m["n_2019"])) / 3
    m["g_post"] = 100 * (np.log(m["n_2025"]) - np.log(m["n_2022"])) / 3
    return m

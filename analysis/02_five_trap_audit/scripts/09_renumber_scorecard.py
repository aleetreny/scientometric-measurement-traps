"""Validate coverage and uniqueness of the canonical scorecard."""
from pathlib import Path

import pandas as pd

scorecard = pd.read_csv(Path(__file__).resolve().parents[1] / "out/five_trap_scorecard.csv")
expected = {f"D{trap}{code}" for trap, codes in enumerate(("abcde", "a", "abc", "abcd", "abc"), 1)
            for code in codes}
assert set(scorecard.diagnostic_id) == expected
assert scorecard.trap_id.eq("T" + scorecard.diagnostic_id.str[1]).all()
assert set(scorecard.verdict_short) <= {"PASS", "FAIL"}
assert not scorecard.duplicated(["diagnostic_id", "case"]).any()
assert len(scorecard) == 19
print(scorecard.groupby("trap_id").verdict_short.value_counts().unstack(fill_value=0))

import pandas as pd
import pytest

from lvtbuild.zoning import load_rules, match_report, validate_rules, zoning_status

TRIAL_CITIES = ["denver", "pittsburgh", "southbend"]


@pytest.mark.parametrize("city", TRIAL_CITIES)
def test_trial_cities_have_valid_setup(city):
    assert zoning_status(city).complete
    rules = load_rules(city)
    assert (rules["multifamily_allowed"] == "by-right").any()


def test_validator_flags_text_in_numeric_columns():
    df = load_rules("southbend").copy()
    df["max_height_ft"] = df["max_height_ft"].astype(object)
    df.loc[0, "max_height_ft"] = "45 (60 with bonus)"
    assert any("max_height_ft" in p for p in validate_rules(df))


def test_validator_flags_missing_source():
    df = load_rules("southbend").copy()
    row = df.index[df["multifamily_allowed"] == "by-right"][0]
    df.loc[row, "source_url"] = None
    assert any("without a source" in p for p in validate_rules(df))


def test_match_report():
    rules = pd.DataFrame({"zone_code": ["A", "B"]})
    rep = match_report(pd.Series(["A", "A", "B", "C"]), rules)
    assert rep["matched"] == 3
    assert rep["matched_share"] == 0.75
    assert rep["top_unmatched"] == {"C": 1}

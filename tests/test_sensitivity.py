import json
from copy import deepcopy
from pathlib import Path

import pytest

from sealed_bid_sourcing.sensitivity import award_changes


ROOT = Path(__file__).resolve().parents[1]


def test_switches_preserve_no_award_and_do_not_compound():
    initial = json.loads((ROOT / "scenarios/v0_10x5.json").read_text(encoding="utf-8"))
    saved = deepcopy(initial)
    rows = award_changes(initial, "L4")
    assert [(r["multiplier"], r["winner"]) for r in rows] == [
        (0, "S07"), (0.3, "S09"), (0.6, "S04"), (1.0, "S02"), (1.3, None),
    ]
    assert rows[-1]["price"] is None
    assert len(award_changes(initial, "L2")) == 1
    assert initial == saved


def test_switches_on_the_reader_path():
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=35).run()
    app.selectbox[-1].select("L4").run()
    assert not app.exception
    assert app.dataframe[-1].value["winner"].tolist() == ["S07", "S09", "S04", "S02", "Unassigned"]
    app.selectbox[-1].select("L2").run()
    assert app.dataframe[-1].value["winner"].tolist() == ["S08"]

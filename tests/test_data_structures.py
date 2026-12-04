import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_builtin_structures_demo_runs(capsys):
    runpy.run_path(str(ROOT / "data_structures" / "python_builtin_structures.py"), run_name="__main__")
    out = capsys.readouterr().out
    assert "Union with {4, 5, 6}" in out and "Get value for key 'a': 1" in out


def test_deck_sorting_produces_ordered_52_cards(capsys):
    ns = runpy.run_path(str(ROOT / "data_structures" / "deck_of_cards_sorting.py"))
    df = ns["df_sorted"]
    assert len(df) == 52
    assert list(df.iloc[0]) == ["2", "Hearts"] and list(df.iloc[-1]) == ["Ace", "Spades"]

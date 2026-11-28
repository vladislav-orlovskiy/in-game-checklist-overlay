from checklist_overlay.models import ChecklistItem, OverlayState
from checklist_overlay.storage import JsonStateStore


def _tab_names(state: OverlayState) -> list[str]:
    return [checklist.name for checklist in state.checklists]


def test_missing_file_gives_default_state(tmp_path):
    assert _tab_names(JsonStateStore(tmp_path / "state.json").load()) == ["Daily", "Weekly"]


def test_save_then_load_round_trips(tmp_path):
    store = JsonStateStore(tmp_path / "nested" / "state.json")
    state = OverlayState(notes="Guild event Saturday")
    state.checklists[0].items.append(ChecklistItem(text="Dungeon runs (3)"))
    store.save(state)
    assert store.load() == state
    assert not list(tmp_path.rglob("*.tmp"))


def test_broken_file_is_set_aside_not_overwritten(tmp_path):
    path = tmp_path / "state.json"
    path.write_text("{not json", encoding="utf-8")
    assert _tab_names(JsonStateStore(path).load()) == ["Daily", "Weekly"]
    assert not path.exists()
    assert len(list(tmp_path.glob("state.json.broken-*"))) == 1

"""Unit tests for the hand-written strategies. Standard library plus pytest only."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
NOW = "2026-01-10T00:00:00Z"
LATER = "2026-01-10T06:00:00Z"
EARLIER = "2026-01-09T18:00:00Z"


def load(agent):
    path = ROOT / agent / "my_strategy.py"
    spec = importlib.util.spec_from_file_location(f"{agent}_my_strategy", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SCORING = ["agent", "agent_full", "agent_ref", "agent_unified"]
ALL = [*SCORING, "agent_baseline"]


@pytest.fixture(params=SCORING)
def strategy(request):
    return load(request.param)


def tile(tile_id, gain=100.0, **extra):
    return {
        "tile_id": tile_id,
        "program": "DARK",
        "request_id": "",
        "region_id": "R1",
        "scheduling_class": "FLEXIBLE",
        "nominal_exptime_seconds": 900,
        "estimated_total_gain": gain,
        "estimated_science_score": gain,
        **extra,
    }


def snapshot(windows=(), **extra):
    return {
        "cursor": {"timestamp_utc": NOW},
        "weekly": {"tile_windows": [{"tile_id": t, "window_end_utc": end} for t, end in windows]},
        **extra,
    }


@pytest.mark.parametrize("agent", ALL)
def test_waits_only_when_there_is_nothing_to_observe(agent):
    choose = load(agent).choose_action
    assert choose([], snapshot(), {}) is None
    assert choose([tile("A")], snapshot(), {})["tile_id"] == "A"


@pytest.mark.parametrize("agent", ALL)
def test_keeps_the_platform_order_when_nothing_is_urgent(agent):
    picked = load(agent).choose_action([tile("A", 200), tile("B", 100)], snapshot(), {})
    assert picked["tile_id"] == "A"


def test_required_tile_on_its_last_window_beats_a_higher_gain(strategy):
    candidates = [tile("A", 300), tile("B", 100, scheduling_class="REQUIRED")]
    picked = strategy.choose_action(candidates, snapshot([("A", LATER), ("B", LATER)]), {})
    assert picked["tile_id"] == "B"
    assert "required tile" in picked["reason"]


def test_past_windows_are_not_counted_as_chances(strategy):
    now = strategy._utc(NOW)
    snap = snapshot([("A", EARLIER), ("A", LATER), ("B", EARLIER)])
    snap["night_start"] = {"tile_windows": [{"tile_id": "A", "window_end_utc": LATER}]}
    assert strategy.remaining_chances(snap, now) == {"A": 2}


def test_region_shortfall_never_goes_negative(strategy):
    snap = {"progress": {"flexible_completed_by_region": {"R1": 0, "R2": 3, "R3": 9, "R4": None}}}
    assert strategy.region_shortfall(snap) == {"R1": 4, "R2": 1, "R3": 0, "R4": 4}


def test_only_requests_due_within_a_day_are_urgent(strategy):
    snap = {
        "active_requests": [
            {"request_id": "soon", "deadline_utc": LATER},
            {"request_id": "far", "deadline_utc": "2026-01-20T00:00:00Z"},
            {"request_id": "undated"},
            {"deadline_utc": LATER},
        ]
    }
    assert strategy.expiring_requests(snap, strategy._utc(NOW)) == {"soon"}


@pytest.mark.parametrize("agent,expected", [("agent", "A"), ("agent_full", "B"), ("agent_unified", "B")])
def test_expiring_request_rule_is_off_in_agent_and_on_in_the_experiments(agent, expected):
    snap = snapshot(active_requests=[{"request_id": "Q", "deadline_utc": LATER}])
    picked = load(agent).choose_action([tile("A", 200), tile("B", 100, request_id="Q")], snap, {})
    assert picked["tile_id"] == expected


def test_coverage_weight_reads_the_config_and_survives_bad_values(strategy):
    assert strategy.coverage_weight({"score_config": {"coverage_bonus_weight": 0.35}}) == 0.35
    assert strategy.coverage_weight({"score_config": {"coverage_bonus_weight": "bad"}}) == 0.0
    assert strategy.coverage_weight({}) == 0.0


def test_evenness_rewards_the_less_covered_region(strategy):
    done = {"R1": 4, "R2": 1}
    assert strategy._evenness_gain(done, "R2", 2) > 0 > strategy._evenness_gain(done, "R1", 2)
    assert strategy._evenness_gain({}, "R1", 8) == 0.0
    assert strategy._evenness_gain(done, None, 2) == 0.0


def test_coverage_can_outweigh_a_small_gain_and_is_remembered(strategy):
    snap = snapshot(score_config={"coverage_bonus_weight": 0.35})
    memory = {"_coverage": {"R1": 4, "R2": 1}, "_science": 10_000.0}
    picked = strategy.choose_action([tile("A", 101), tile("B", 100, region_id="R2")], snap, memory)
    assert picked["tile_id"] == "B"
    assert memory["_coverage"] == {"R1": 4, "R2": 2}
    assert memory["_science"] == 10_100.0


@pytest.mark.parametrize("value", [None, "", "not a date", 5])
def test_bad_timestamps_are_ignored(strategy, value):
    assert strategy._utc(value) is None

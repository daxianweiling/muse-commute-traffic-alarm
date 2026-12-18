#!/usr/bin/env python3
"""Offline tests for the parameter derivation. No network, no key."""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from amap_commute import derive, load_config  # noqa: E402

BASE = {
    "travel_mode": "driving",
    "origin": "a",
    "destination": "b",
    "wake_time": "07:30",
    "early_minutes": 15,
    "departure_time": "08:10",
    "latest_arrival": "09:00",
    "check_lead_minutes": 5,
    "recheck_before_departure": 20,
    "timezone": "Asia/Shanghai",
}


def test_example_derivation():
    result = derive(dict(BASE, normal_duration_minutes=35))
    assert result["early_alarm"] == "07:15", result
    assert result["first_check"] == "07:10", result
    assert result["recheck"] == "07:50", result
    assert result["threshold_minutes"] == 50, result
    assert result["warnings"] == [], result


def test_threshold_at_normal_duration_warns():
    result = derive(dict(BASE, normal_duration_minutes=50))
    assert any("almost every day" in w for w in result["warnings"]), result


def test_threshold_override():
    result = derive(dict(BASE, threshold_minutes=40))
    assert result["threshold_minutes"] == 40, result


def test_missing_personal_fields_rejected(tmp_path=None):
    path = "/tmp/commute-alarm-test-config.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"origin": "a"}, fh)
    try:
        load_config(path)
    except SystemExit as exc:
        assert "no defaults" in str(exc), exc
    else:
        raise AssertionError("missing personal fields must be rejected")


def test_travel_modes():
    for mode in ("driving", "bicycling", "electrobike", "transit", "walking"):
        result = derive(dict(BASE, travel_mode=mode))
        assert result["travel_mode"] == mode, result
        assert result["threshold_minutes"] == 50, result
    path = "/tmp/commute-alarm-test-config.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(dict(BASE, travel_mode="骑行"), fh, ensure_ascii=False)
    assert load_config(path)["travel_mode"] == "bicycling"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(dict(BASE, travel_mode="teleport"), fh)
    try:
        load_config(path)
    except SystemExit as exc:
        assert "travel_mode" in str(exc), exc
    else:
        raise AssertionError("unknown travel mode must be rejected")


if __name__ == "__main__":
    test_example_derivation()
    test_threshold_at_normal_duration_warns()
    test_threshold_override()
    test_missing_personal_fields_rejected()
    test_travel_modes()
    print("all derive tests passed")

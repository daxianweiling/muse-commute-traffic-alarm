#!/usr/bin/env python3
"""Commute traffic check with the Amap (Gaode) Web Service API.

The script only queries traffic and derives schedule parameters. Waking the
user up is the agent platform's job (scheduled tasks plus a message or alarm).

The Amap key is read from the AMAP_KEY environment variable. Never put the
key in the config file, in code, or in a chat message.

Usage:
  AMAP_KEY=... python3 amap_commute.py check --config config.json
  python3 amap_commute.py derive --config config.json
  AMAP_KEY=... python3 amap_commute.py geocode --address "某小区" --city "南京"
"""

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

HOST = "restapi.amap.com"

# Personal fields have no defaults. They must come from the user's own
# attendance time and route, so the installer has to ask for them.
REQUIRED_FIELDS = [
    "origin",
    "destination",
    "wake_time",
    "early_minutes",
    "departure_time",
    "latest_arrival",
]

# Relative offsets only. These are not clock times and stay adjustable.
RELATIVE_DEFAULTS = {
    "check_lead_minutes": 5,        # first check this long before the early alarm
    "recheck_before_departure": 20,  # recheck this long before departure
    "timezone": "Asia/Shanghai",
    "city": "",
}


def parse_time(value, field):
    try:
        hours, minutes = str(value).split(":")
        total = int(hours) * 60 + int(minutes)
    except (ValueError, AttributeError):
        raise SystemExit(f"config field {field} must look like HH:MM, got {value!r}")
    if not 0 <= total < 24 * 60:
        raise SystemExit(f"config field {field} is out of range: {value!r}")
    return total


def fmt(total_minutes):
    total_minutes %= 24 * 60
    return f"{total_minutes // 60:02d}:{total_minutes % 60:02d}"


def load_config(path):
    with open(path, encoding="utf-8") as fh:
        config = json.load(fh)
    missing = [f for f in REQUIRED_FIELDS if config.get(f) in (None, "")]
    if missing:
        raise SystemExit(
            "config is missing personal fields with no defaults: "
            + ", ".join(missing)
            + ". Ask the user for their wake time, early minutes, departure "
              "time, latest arrival, origin and destination first."
        )
    for key, value in RELATIVE_DEFAULTS.items():
        config.setdefault(key, value)
    return config


def derive(config):
    wake = parse_time(config["wake_time"], "wake_time")
    departure = parse_time(config["departure_time"], "departure_time")
    latest = parse_time(config["latest_arrival"], "latest_arrival")
    early_alarm = wake - int(config["early_minutes"])
    first_check = early_alarm - int(config["check_lead_minutes"])
    recheck = departure - int(config["recheck_before_departure"])
    threshold = config.get("threshold_minutes")
    if threshold is None:
        threshold = latest - departure
    threshold = int(threshold)

    warnings = []
    if threshold <= 0:
        warnings.append("threshold is not positive, latest_arrival must be after departure_time")
    normal = config.get("normal_duration_minutes")
    if normal is not None and threshold <= int(normal):
        warnings.append(
            "threshold is at or below the normal commute duration, so the alarm "
            "would fire almost every day. The departure time is probably too tight."
        )
    if early_alarm >= departure:
        warnings.append("early alarm is not before departure, check wake_time and early_minutes")
    if recheck <= first_check:
        warnings.append("recheck is not after the first check, check the relative offsets")

    return {
        "early_alarm": fmt(early_alarm),
        "first_check": fmt(first_check),
        "recheck": fmt(recheck),
        "threshold_minutes": threshold,
        "timezone": config["timezone"],
        "warnings": warnings,
    }


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused")


def amap_get(path, params, key):
    params = dict(params, key=key)
    url = f"https://{HOST}{path}?" + urllib.parse.urlencode(params)
    last_error = None
    for attempt in range(3):
        try:
            request = urllib.request.Request(url)
            with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if str(data.get("status")) != "1":
                raise RuntimeError(
                    f"Amap API error infocode={data.get('infocode')} info={data.get('info')}"
                )
            return data
        except Exception as exc:  # retry transient network failures only a few times
            last_error = exc
            if attempt < 2:
                time.sleep(1 + attempt)
    raise SystemExit(f"Amap request failed after retries: {last_error}")


def get_key():
    key = os.environ.get("AMAP_KEY", "").strip()
    if not key:
        raise SystemExit(
            "AMAP_KEY is not set. Each user applies for their own Amap Web "
            "Service key and provides it through the environment or the "
            "platform credential store, never in chat or in the config file."
        )
    return key


def resolve_point(value, city, key):
    """Accept 'lng,lat' coordinates or a plain address to geocode."""
    text = str(value).strip()
    parts = text.split(",")
    if len(parts) == 2:
        try:
            float(parts[0]); float(parts[1])
            return text
        except ValueError:
            pass
    data = amap_get("/v3/geocode/geo", {"address": text, "city": city}, key)
    geocodes = data.get("geocodes") or []
    if not geocodes:
        raise SystemExit(f"could not geocode address: {text}")
    return geocodes[0]["location"]


def check(config, key):
    origin = resolve_point(config["origin"], config["city"], key)
    destination = resolve_point(config["destination"], config["city"], key)
    # strategy 10 is Amap's recommended route. extensions=base keeps the
    # response small. The API reports current traffic only, it cannot
    # predict the duration at a future departure time.
    route = amap_get("/v3/direction/driving", {
        "origin": origin,
        "destination": destination,
        "strategy": "10",
        "extensions": "base",
    }, key)
    paths = route.get("route", {}).get("paths", [])
    if not paths:
        raise SystemExit("Amap returned no driving paths for this origin and destination")
    parsed = [{
        "duration_minutes": round(int(p["duration"]) / 60, 1),
        "distance_km": round(int(p["distance"]) / 1000, 1),
    } for p in paths]
    fastest = min(p["duration_minutes"] for p in parsed)

    ox, oy = map(float, origin.split(","))
    dx, dy = map(float, destination.split(","))
    rectangle = f"{min(ox, dx)},{min(oy, dy)};{max(ox, dx)},{max(oy, dy)}"
    traffic = amap_get("/v3/traffic/status/rectangle",
                       {"rectangle": rectangle, "level": "6"}, key)
    info = traffic.get("trafficinfo", {})

    schedule = derive(config)
    return {
        "fastest_minutes": fastest,
        "paths": parsed,
        "traffic_description": info.get("description", ""),
        "traffic_evaluation": info.get("evaluation", {}),
        "threshold_minutes": schedule["threshold_minutes"],
        "congested": fastest >= schedule["threshold_minutes"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_derive = sub.add_parser("derive", help="derive check times and threshold from personal inputs")
    p_derive.add_argument("--config", required=True)

    p_check = sub.add_parser("check", help="query current commute traffic once")
    p_check.add_argument("--config", required=True)

    p_geo = sub.add_parser("geocode", help="turn an address into lng,lat coordinates")
    p_geo.add_argument("--address", required=True)
    p_geo.add_argument("--city", default="")

    args = parser.parse_args()
    if args.command == "geocode":
        key = get_key()
        print(resolve_point(args.address, args.city, key))
        return
    config = load_config(args.config)
    if args.command == "derive":
        print(json.dumps(derive(config), ensure_ascii=False, indent=2))
    elif args.command == "check":
        print(json.dumps(check(config, get_key()), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

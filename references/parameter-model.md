# Parameter model

Every clock time in this skill is personal. It comes from the user's
attendance time and route, so the skill ships no default times and no
default threshold. The installer asks four questions and derives the rest.

## Inputs the user provides

- `wake_time`: the usual wake alarm.
- `early_minutes`: how many minutes earlier the user is willing to wake
  when traffic is bad.
- `departure_time`: the usual time they leave.
- `latest_arrival`: the latest time they must arrive.
- `origin` and `destination`: precise points, ideally parking entrances,
  as addresses or `lng,lat` coordinates.
- `normal_duration_minutes`: optional, used only for validation.

## Derived values

- Early alarm = `wake_time` minus `early_minutes`.
- First check = early alarm minus `check_lead_minutes` (relative offset,
  default 5, adjustable). The gap exists so the check can finish and set
  the alarm before it should ring.
- Congestion threshold = `latest_arrival` minus `departure_time`. At or
  above it, leaving at the usual time makes the user late.
- Recheck = `departure_time` minus `recheck_before_departure` (relative
  offset, default 20, adjustable).

## Validation

- A threshold at or below the normal commute duration means the alarm
  would fire almost every day. The departure time is too tight, and the
  installer should raise that before creating tasks.
- An early alarm at or after departure, or a recheck at or before the
  first check, means the inputs contradict each other.
- Run `python3 scripts/amap_commute.py derive --config config.json` and
  show the derived values and warnings to the user before scheduling
  anything.

## Worked example with invented numbers

`examples/example-config.json` uses invented values: wake 07:30, early 15
minutes, departure 08:10, latest arrival 09:00. The derivation gives an
early alarm at 07:15, a first check at 07:10, a recheck at 07:50, and a
threshold of 50 minutes. These numbers illustrate the arithmetic only.

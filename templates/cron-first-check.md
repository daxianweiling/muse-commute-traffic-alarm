# Template: first commute check

Fill every `{{placeholder}}` from the derive step and the user's config before
creating the scheduled task. Schedule it daily at `{{first_check}}` in
`{{timezone}}`. Daily triggering plus the in-task workday decision covers
make-up workdays and skips statutory holidays.

---

Every day at {{first_check}} ({{timezone}}), run the commute duration check
for the user. Act fast, the early alarm decision must finish before
{{early_alarm}}.

Background: the user commutes by {{travel_mode}} from {{origin}} to
{{destination}} on China statutory workdays. Their usual wake alarm is
{{wake_time}}, they usually leave at {{departure_time}}, and they must
arrive by {{latest_arrival}}. Waking {{early_minutes}} minutes early is
enough when the commute is slow, so the early alarm is {{early_alarm}}. A
fastest plan of {{threshold_minutes}} minutes or more means leaving at the
usual time would make them late. A recheck runs at {{recheck}} because
the duration can change before departure. The Amap API reports current
durations only and cannot predict a future departure. For driving, slow
means congestion; for cycling, e-bike and walking it means closures or
detours; for transit the duration includes waiting and transfers, and
leaving early means catching an earlier service.

1. Decide first whether today is a China statutory workday, from the State
   Council holiday arrangement for the year, including make-up workdays.
   On a non-workday, end without querying and without messaging.
   Only search the web when the date is near a holiday or make-up day and
   the answer is uncertain.
2. On a workday, run the check script once and read the fastest plan
   duration and, for driving, the congested roads description.
3. Fastest plan below {{threshold_minutes}} minutes: set no alarm, send no
   message, end.
4. Fastest plan at or above {{threshold_minutes}} minutes: create a
   one-off reminder for today at {{early_alarm}} with the stable per-day id
   `commute-alarm-YYYYMMDD`, telling the user to get up now and leave
   early, naming the fastest duration and the reason it is slow. Append a
   marker line with the date, reason=traffic, and the duration to the
   marker file the recheck reads. Append only, never overwrite, because
   the weather module may already have recorded reason=weather. After the
   alarm is set, send no extra message now.
5. If the per-day alarm already exists, treat it as set, append the marker,
   and end silently.
6. If creating the alarm fails, retry once, then message the user
   immediately saying the alarm could not be set and to get up now. If it
   is already past {{early_alarm}}, skip the alarm and send that urgent
   message directly.
7. If the query fails on a workday, message the user that the commute
   could not be checked and to glance at their navigation app before
   leaving. Never invent a duration.

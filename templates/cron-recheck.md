# Template: commute recheck before departure

Fill every `{{placeholder}}` from the derive step and the user's config before
creating the scheduled task. Schedule it daily at `{{recheck}}` in
`{{timezone}}`.

---

Every day at {{recheck}} ({{timezone}}), recheck the {{travel_mode}}
commute duration for the user, who usually leaves at {{departure_time}}
and must arrive by {{latest_arrival}}. The first check at {{first_check}}
may already have set a {{early_alarm}} alarm when the fastest plan reached
{{threshold_minutes}} minutes. This recheck sees whether the duration
changed.

1. Decide first whether today is a China statutory workday, from the State
   Council holiday arrangement for the year, including make-up workdays.
   On a non-workday, end without querying and without messaging.
2. On a workday, run the check script once and read the fastest plan
   duration and, for driving, the congested roads description.
3. Fastest plan at or above {{threshold_minutes}} minutes: remind the
   user to leave now, naming the fastest duration and the reason it is
   slow; for transit, say which earlier service to catch.
   Delete today's alarm marker afterwards if it exists.
4. Fastest plan below {{threshold_minutes}} minutes: read today's alarm
   marker and its recorded reasons. Marker has reason=traffic and no
   reason=weather: tell the user the commute has eased, name the fastest
   duration, and say there is no need to rush. Marker has reason=weather:
   send nothing, because a weather-driven early departure is not cancelled
   by an easier commute. No marker: send nothing. Delete the marker after
   handling it.
5. If the query fails on a workday, message the user that the commute
   could not be checked and to glance at their navigation app before
   leaving. Never invent a duration.

# Template: optional weather and umbrella module

Opt-in only. Fill every `{{placeholder}}` from the user's own routine before
creating the scheduled task. The morning window comes from the user's
departure time, the evening window from their return time. Ask for both,
never default them.

---

Every day at {{weather_check}} ({{timezone}}), check the weather for the
user's commute. They leave around {{departure_time}} and return around
{{return_time}}. Walking between home and the car takes about
{{walk_minutes}} minutes, so rain near departure or return means carrying
an umbrella. Heavy rain or snow in the morning commute window can gridlock
the route, so it shares the same {{early_alarm}} early alarm as the traffic
check. Evening rain only means an umbrella, never an alarm.

1. Decide first whether today is a China statutory workday, from the State
   Council holiday arrangement for the year, including make-up workdays.
   On a non-workday, end without messaging.
2. On a workday, get current conditions and hourly forecasts for the
   morning window around {{departure_time}} and the evening window around
   {{return_time}}. Other hours do not matter.
3. No rain or snow in either window and none falling now: send nothing.
4. Rain or snow in either window: remind the user to carry an umbrella,
   naming the city, type, intensity, and window. Morning precipitation
   also means possible congestion and slippery roads.
5. Heavy morning rain or snow in the commute window only: send an urgent
   reminder now and create the one-off {{early_alarm}} alarm with the same
   stable per-day id `commute-alarm-YYYYMMDD` the traffic check uses, so
   both together still produce one alarm. Append a marker line with the
   date and reason=weather, append only, never overwrite. If the alarm
   cannot be created, say so plainly in the urgent reminder.
6. If weather data cannot be fetched or contradicts itself, tell the user
   it could not be confirmed and to glance outside before leaving.

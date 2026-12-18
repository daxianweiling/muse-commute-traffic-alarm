# Muse Commute Traffic Alarm

A Muse personal-assistant skill. 根据通勤路况决定工作日闹钟，为堵车情况留足时间。

## Collect the personal parameters first

- Ask the user for their usual wake alarm time, how many minutes earlier they are willing to wake when traffic is bad, their usual departure time, and the latest time they must arrive. These four inputs decide every clock time in the setup.

- Ask for the origin and destination as precise points such as a parking lot entrance. A neighbourhood or office name alone can shift the route by minutes.

- Never default the wake time, early minutes, departure time, latest arrival, or congestion threshold to anyone else's values. They come from the user's attendance time and route, and a copied value wakes the user at the wrong time or misses the lateness line.

- Keep only relative offsets adjustable, such as checking a few minutes before the early alarm so there is time to set it, and rechecking a while before departure.

## Derive the schedule and validate it

- Run `python3 scripts/amap_commute.py derive --config config.json` and show the user the derived first check, early alarm, recheck, and threshold before creating any scheduled task.

- Treat the threshold as latest arrival minus departure time. At or above the threshold, leaving at the usual time makes the user late.

- Stop and discuss the inputs when the derive step warns that the threshold is at or below the normal commute duration. The alarm would fire almost every day, which means the departure time itself is too tight.

- Confirm the derived times with the user in plain words, naming which input produced which time, so a wrong input is easy to spot.

## Set up the Amap key and the route

- Have the user apply for their own Amap Web Service key and provide it through the platform credential store or the `AMAP_KEY` environment variable. Never ask for the key in chat, never write it into the config file, and never share one key between users.

- Run one live check with `python3 scripts/amap_commute.py check --config config.json` during setup and compare the distance and duration with the route the user actually drives. Recalibrate the origin or destination when they do not match.

- Remember the Amap Web Service API reports current traffic only. It cannot predict the duration at a future departure time, which is why the flow checks early and rechecks before departure instead of trusting one early reading.

## Create the two scheduled checks

- Create the first check as a daily scheduled task at the derived first check time, using the template in `templates/cron-first-check.md` with the derived values filled in. Daily triggering plus an in-task workday decision covers make-up workdays and skips statutory holidays, which a Monday to Friday schedule cannot express.

- Create the recheck as a daily scheduled task at the derived recheck time, using `templates/cron-recheck.md`.

- Decide China statutory workdays inside each run from the State Council holiday arrangement for the year, including make-up workdays. On a non-workday, end the run without querying traffic and without messaging the user.

- Judge congestion by the fastest route the API returns. When even the fastest route reaches the threshold, waking early is the only option left. When a slower usual route is congested but a faster alternative exists, the recheck message names the congested roads so the user can reroute.

- Set the early alarm as a one-off scheduled reminder for that day at the derived early alarm time, with a stable per-day id so the optional weather module and the traffic check never create two alarms. Write an append-only marker recording the alarm reason, because the recheck must not cancel a weather-driven early departure just because traffic eased.

- Say plainly in the same message when the alarm could not be set, and wake the user immediately instead. A silently missing alarm is the failure this skill exists to prevent.

## Handle the recheck outcomes

- Remind the user to leave now when the recheck still reaches the threshold, naming the fastest duration and the congested roads.

- Tell the user traffic has eased and there is no need to rush only when an early alarm was set for traffic reasons and the recheck is below the threshold.

- Stay silent when no alarm was set and traffic is below the threshold, and stay silent about rushing when the alarm was set for weather reasons.

- Report a failed traffic query on a workday instead of staying silent, and tell the user to glance at their navigation app before leaving. Never invent a duration.

## Optional weather and umbrella module

- Offer the module in `templates/cron-weather-umbrella-optional.md` only as an opt-in. Derive its morning window from the user's departure time and ask for their evening return window instead of defaulting either one.

- Share the same per-day alarm id and append-only marker with the traffic checks, so heavy morning rain or snow and congestion together still produce one alarm.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [Amap Open Platform](https://lbs.amap.com/) for applying for the Web Service key. The user logs in and creates the key themselves, the agent never receives the key in chat.

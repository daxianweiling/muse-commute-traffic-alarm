# Applying for an Amap Web Service key

Each user needs their own key. The free quota is far more than two checks
per workday. Never share a key between users, and never paste a key into a
chat, a config file, or a repository.

1. Open the Amap Open Platform at https://lbs.amap.com/ and log in.
2. Complete the developer profile and identity verification if asked.
   A personal developer account is enough.
3. Open the console, go to application management, and create an
   application. Any name works, choose a travel related type.
4. Add a key to the application. The service platform must be
   **Web Service** (Web服务), other platform types will not work with this
   script.
5. Provide the key to the agent through the platform credential store, or
   set it as the `AMAP_KEY` environment variable where the script runs.

Notes from real use:

- The route APIs report current durations only. Passing a future
  departure time does not produce a future duration, which is why the flow
  checks early and rechecks before departure.
- Driving uses the v3 driving endpoint with `strategy=10` and
  `extensions=base`, plus the traffic rectangle endpoint for a plain
  language description of congested roads. Bicycling, electrobike and
  walking use the v5 direction endpoints with `show_fields=cost`, where
  the duration sits under each plan's `cost`. Transit uses the v5
  integrated endpoint with `strategy=8` (shortest total time); its
  duration includes waiting and transfers, and it needs Amap citycodes,
  which the script auto-detects from the origin when the config leaves
  `city_code` empty.
- Requests occasionally drop. The script retries a few times, and the
  scheduled task should report a failed check on a workday instead of
  staying silent.

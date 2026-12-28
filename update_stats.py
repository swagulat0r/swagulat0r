import json, time, datetime, urllib.request

PLACES = [114574503491412, 5091168206, 6897226634, 139766023909499, 4637668954,
    127380660530951, 118510517937460, 129238749732563, 80003276594057,
    109986915750862, 8232438881, 16898395158, 10914683361, 129120090783933,
    110823256031006, 91337908259795, 8438158667, 92556658033628, 11748734811]

def get(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                return json.load(r)
        except Exception as e:
            print("Retrying", url, e)
            time.sleep(5 * (attempt + 1))
    return None

ids = {}
for place in PLACES:
    data = get(f"https://apis.roblox.com/universes/v1/places/{place}/universe")
    if data and data.get("universeId"):
        ids[data["universeId"]] = place
    time.sleep(1)

result = get("https://games.roblox.com/v1/games?universeIds=" + ",".join(map(str, ids)))
games = [{"name": g["name"], "url": f"https://www.roblox.com/games/{ids[g['id']]}",
          "playing": g["playing"], "visits": g["visits"], "favorites": g["favoritedCount"]}
         for g in (result or {}).get("data", [])]

if not games:
    raise SystemExit("No data from Roblox, keeping the old stats")

games.sort(key=lambda g: g["visits"], reverse=True)
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
with open("stats.json", "w") as f:
    json.dump({"updated": now, "games": games}, f, indent=2)
print(f"Saved {len(games)} games")

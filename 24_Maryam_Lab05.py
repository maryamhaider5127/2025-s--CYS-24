
import csv, heapq, math
import matplotlib.pyplot as plt

# ---- 1. Load the two CSV files ----
graph, coords = {}, {}
with open(r"C:\Users\my computer & laptop\Downloads\lab05_task3_pakistan_roads.csv") as f:
    for r in csv.DictReader(f):
        a, b, km = r["origin"], r["destination"], float(r["distance"])
        graph.setdefault(a, {})[b] = km
        graph.setdefault(b, {})[a] = km          # roads work both ways
with open(r"C:\Users\my computer & laptop\Downloads\lab05_task3_city_coordinates.csv") as f:
    for r in csv.DictReader(f):
        coords[r["city"]] = (float(r["latitude"]), float(r["longitude"]))
print("Cities:", len(graph), "| Roads:", sum(len(v) for v in graph.values()) // 2)

# ---- 2. Straight-line distance (Haversine) in km ----
def haversine(c1, c2):
    la1, lo1 = map(math.radians, coords[c1])
    la2, lo2 = map(math.radians, coords[c2])
    a = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 6371 * 2 * math.asin(math.sqrt(a))

# ---- Part A: distances to Quetta + admissibility check ----
print("\nPart A: straight-line distance to Quetta")
for c in ["Lahore", "Multan", "Karachi", "Islamabad", "Peshawar"]:
    print(f"  {c:10s} {haversine(c, 'Quetta'):7.1f} km")
print("Roads shorter than their straight line (should be none):")
bad = [(a, b) for a in graph for b in graph[a] if a < b and haversine(a, b) > graph[a][b]]
print("  ", bad if bad else "None")

# ---- Part B: one search function (h=0 -> Dijkstra, Haversine -> A*) ----
# g_map = the road graph to use (normal graph by default, so closed roads can be tested in Part D)
# log   = optional list, the expanded cities are added to it (used for the map)
def search(start, goal, h, g_map=None, log=None):
    g_map = g_map if g_map is not None else graph
    queue = [(h(start, goal), 0, start, [start])]    # (f, g, city, path)
    best, expanded = {start: 0}, 0
    while queue:
        f, g, city, path = heapq.heappop(queue)
        if g > best[city]:                           # old, worse entry
            continue
        expanded += 1
        if log is not None:
            log.append(city)
        if city == goal:
            return path, g, expanded
        for nxt, km in g_map[city].items():
            ng = g + km
            if ng < best.get(nxt, float("inf")):
                best[nxt] = ng
                heapq.heappush(queue, (ng + h(nxt, goal), ng, nxt, path + [nxt]))
    return None, None, expanded                      # no route exists

zero = lambda c, goal: 0
astar = haversine
double = lambda c, goal: 2 * haversine(c, goal)      # over-estimating heuristic

trips = [("Lahore","Quetta"), ("Islamabad","Quetta"), ("Karachi","Lahore"),
         ("Peshawar","Quetta"), ("Sialkot","Sukkur")]

print("\nPart B: Dijkstra vs A*")
saves = []
for s, t in trips:
    pd, kd, ed = search(s, t, zero)
    pa, ka, ea = search(s, t, astar)
    saves.append((ed - ea) / ed * 100)
    print(f"{s} -> {t}: {' > '.join(pa)}")
    print(f"   Distance D/A*: {kd:.0f} / {ka:.0f} km | Expanded D/A*: {ed} / {ea} | Saving {saves[-1]:.0f}%")
print(f"Average saving: {sum(saves)/len(saves):.1f}%")

# ---- Part C: over-estimating heuristic (2 x Haversine) ----
print("\nPart C: h = Haversine vs h = 2 x Haversine")
for s, t in trips:
    _, k1, _ = search(s, t, astar)
    _, k2, _ = search(s, t, double)
    print(f"{s} -> {t}: {k1:.0f} km vs {k2:.0f} km | extra {k2-k1:.0f} km | shortest? {k2 == k1}")

# ---- Part D: closed roads and weak points ----
# Q8: close each road of the best Lahore -> Quetta route, one at a time, and run A* again
print("\nPart D (Q8): closed roads on the Lahore -> Quetta route")
best_route, best_km, _ = search("Lahore", "Quetta", astar)
print("Best route:", " > ".join(best_route), f"({best_km:.0f} km)")
for a, b in zip(best_route, best_route[1:]):
    # copy of the graph without this road (removed in both directions)
    g2 = {city: dict(nb) for city, nb in graph.items()}
    del g2[a][b]
    del g2[b][a]
    p, km, _ = search("Lahore", "Quetta", astar, g2)
    print(f"  Closed {a} - {b}: {' > '.join(p)} | {km:.0f} km | extra {km - best_km:.0f} km")

# Q9: cities that have only one road
print("\nPart D (Q9): cities with only one road")
for city in graph:
    if len(graph[city]) == 1:
        (nb, km), = graph[city].items()
        print(f"  {city}: only road is {city} - {nb} ({km:.0f} km)")
        g2 = {c: dict(n) for c, n in graph.items()}
        del g2[city][nb]
        del g2[nb][city]
        p, _, _ = search("Islamabad", city, astar, g2)
        print(f"  Route Islamabad -> {city} after closing it:", "No route found." if p is None else " > ".join(p))

# ---- Bonus (Q5): map for Lahore -> Quetta, Dijkstra and A* ----
# x = longitude, y = latitude, blue dot = expanded city, white dot = not expanded, red line = route
def draw(ax, title, expanded, path):
    for a in graph:
        for b in graph[a]:
            if a < b:
                ax.plot([coords[a][1], coords[b][1]], [coords[a][0], coords[b][0]], color="lightgray", linewidth=1, zorder=1)
    for a, b in zip(path, path[1:]):
        ax.plot([coords[a][1], coords[b][1]], [coords[a][0], coords[b][0]], color="red", linewidth=3, zorder=2)
    for city, (lat, lon) in coords.items():
        ax.scatter(lon, lat, s=60, zorder=3, edgecolors="black",
                   facecolors="blue" if city in expanded else "white")
        ax.annotate(city, (lon, lat), xytext=(4, 4), textcoords="offset points", fontsize=7)
    ax.set_title(title)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")

log_d, log_a = [], []
path_d, _, _ = search("Lahore", "Quetta", zero, None, log_d)
path_a, _, _ = search("Lahore", "Quetta", astar, None, log_a)
fig, axes = plt.subplots(1, 2, figsize=(14, 7))
draw(axes[0], f"Dijkstra: Lahore to Quetta ({len(log_d)} cities expanded)", set(log_d), path_d)
draw(axes[1], f"A*: Lahore to Quetta ({len(log_a)} cities expanded)", set(log_a), path_a)
plt.tight_layout()
plt.show()
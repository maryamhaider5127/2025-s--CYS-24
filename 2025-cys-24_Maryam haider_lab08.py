# Lab 08 - Greedy Algorithm 

#  TASK A: coins where greedy works 
def greedy_coins(coins, amount):
    coins = sorted(coins, reverse=True)   # biggest coin first
    taken = []
    for coin in coins:
        while coin <= amount:             # take it while it fits
            taken.append(coin)
            amount = amount - coin
    return taken

print("===== TASK A =====")
for amount in [68, 41, 99]:
    result = greedy_coins([25, 10, 5, 1], amount)
    print("Amount :", amount)
    print("Coins  :", result)
    print("Count  :", len(result))
    print()

# TASK B: coins where greedy fails
print("===== TASK B =====")
for coins, amount in [([4, 3, 1], 6), ([9, 6, 5, 1], 11)]:
    result = greedy_coins(coins, amount)
    print("Coins:", coins, "Amount:", amount)
    print("Greedy gives:", result, "->", len(result), "coins")
print("Best by hand: 3+3 = 2 coins, and 6+5 = 2 coins")
print("Greedy took the big coin first and got stuck with small coins.")
print()

# TASK C: activity selection 
activities = [("A", 1, 4), ("B", 3, 5), ("C", 0, 6), ("D", 5, 7), ("E", 3, 9),
              ("F", 5, 9), ("G", 6, 10), ("H", 8, 11), ("I", 8, 12),
              ("J", 2, 14), ("K", 12, 16)]

def choose_events(rule):
    if rule == "earliest end":
        events = sorted(activities, key=lambda a: a[2])
    elif rule == "earliest start":
        events = sorted(activities, key=lambda a: a[1])
    else:
        events = sorted(activities, key=lambda a: a[2] - a[1])  # shortest
    chosen = []
    last_end = 0
    for event in events:
        if event[1] >= last_end:          # starts after the last one ended
            chosen.append(event)
            last_end = event[2]
    return chosen

print("===== TASK C =====")
for rule in ["earliest end", "earliest start", "shortest duration"]:
    chosen = choose_events(rule)
    print("Rule  :", rule)
    print("Chosen:", chosen)
    print("Count :", len(chosen))
    print()
print("Earliest end time is best: it frees the time as early as possible.")
print()

 #TASK D: map search
# S = start, E = end, # = wall, . = free
grid = [
    "..........",
    "...#......",
    "...#......",
    "...#####..",
    ".S.#...#E.",
    "...#...#..",
    ".......##.",
    "..####.##.",
    ".......##.",
    "..........",
]

def find(grid, letter):
    for r in range(len(grid)):
        for c in range(len(grid[r])):
            if grid[r][c] == letter:
                return (r, c)

def distance(cell, goal):
    # Manhattan distance (the guess "h")
    return abs(cell[0] - goal[0]) + abs(cell[1] - goal[1])

def neighbors(grid, cell):
    r, c = cell
    result = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:   # up, down, left, right
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] != "#":
            result.append((nr, nc))
    return result

def search(grid, use_cost):
    # use_cost False = Greedy (only h).  use_cost True = A* (g + h).
    start = find(grid, "S")
    goal = find(grid, "E")
    waiting = [start]
    came_from = {start: None}
    cost = {start: 0}
    visited = []

    while len(waiting) > 0:
        best = waiting[0]
        for cell in waiting:
            score = distance(cell, goal)
            best_score = distance(best, goal)
            if use_cost:
                score = score + cost[cell]
                best_score = best_score + cost[best]
            if score < best_score:
                best = cell
        waiting.remove(best)
        visited.append(best)
        if best == goal:
            break
        for nxt in neighbors(grid, best):
            new_cost = cost[best] + 1
            if use_cost:
                # A*: accept a cell again if we found a shorter way to it
                if nxt not in cost or new_cost < cost[nxt]:
                    cost[nxt] = new_cost
                    came_from[nxt] = best
                    if nxt not in waiting:
                        waiting.append(nxt)
            else:
                # Greedy: only new cells
                if nxt not in came_from:
                    came_from[nxt] = best
                    cost[nxt] = new_cost
                    waiting.append(nxt)

    if goal not in came_from:
        return visited, []                # no path
    path = []
    cell = goal
    while cell is not None:               # walk back from E to S
        path.append(cell)
        cell = came_from[cell]
    path.reverse()
    return visited, path

def show(grid, visited, path):
    for r in range(len(grid)):
        line = ""
        for c in range(len(grid[r])):
            ch = grid[r][c]
            if ch == ".":
                if (r, c) in path:
                    ch = "*"
                elif (r, c) in visited:
                    ch = "o"
            line = line + ch
        print(line)

def run(name, grid, use_cost):
    visited, path = search(grid, use_cost)
    print(name)
    if len(path) == 0:
        show(grid, visited, [])
        print("No path found")
    else:
        show(grid, visited, path)
        print("Visited cells :", len(visited))
        print("Path length   :", len(path) - 1)
    print()

print("===== TASK D: lab map =====")
run("Greedy", grid, False)
run("A*", grid, True)

# a map where E is closed in by walls
blocked = [
    "S.........",
    "..........",
    "......###.",
    "......#E#.",
    "......###.",
    "..........",
]
print("===== TASK D: no path map =====")
run("Greedy", blocked, False)
run("A*", blocked, True)

# my own map (at least 3 walls)
my_map = [
    "S.#.......",
    ".....#.#..",
    ".##...#...",
    "....#..##.",
    "...#...##.",
    ".......#..",
    ".##...#..E",
]
print("===== TASK D: my own map =====")
run("Greedy", my_map, False)
run("A*", my_map, True)

print("\n===== TASK E: no wall map =====")
open_grid = [
    "..........",
    "..........",
    "..........",
    "..........",
    ".S......E.",
    "..........",
    "..........",
    "..........",
    "..........",
    "..........",
]

run("Greedy", open_grid, False)
run("A*", open_grid, True)
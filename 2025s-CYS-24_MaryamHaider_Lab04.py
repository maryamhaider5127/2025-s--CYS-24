from collections import deque

# Data (copied from Appendix C)
file_system = {
    "/": ["home", "var", "etc", "tmp", "opt"],
    "home": ["alice", "bob", "sara", "shared"],
    "alice": ["resume.pdf", "notes.txt", "projects"],
    "projects": ["ai_lab4.py", "bfs_dfs.ipynb", "data"],
    "data": ["network.csv", "passwords_backup.txt", "scan_results.json"],
    "bob": ["report.docx", "downloads"],
    "downloads": ["setup.exe", "lecture_video.mp4", "invoice.pdf"],
    "sara": ["thesis_draft.docx", "keylogger_test.py"],
    "shared": ["timetable.xlsx", "policy.pdf", "lab_files"],
    "lab_files": ["lab01.py", "lab02.py", "lab03.py"],
    "var": ["www", "log"],
    "www": ["html", "uploads", "logs"],
    "html": ["index.html", "login.php", "style.css"],
    "uploads": ["photo1.jpg", "shell.php", "brochure.pdf"],
    "logs": ["access.log", "error.log"],
    "log": ["syslog", "auth.log"],
    "etc": ["passwd", "shadow", "hosts", "ssh", "cron.d"],
    "ssh": ["sshd_config", "authorized_keys"],
    "cron.d": ["backup_job", "cleanup_job"],
    "tmp": ["session_a1.tmp", ".hidden_miner"],
    "opt": ["tools"],
    "tools": ["scan.sh", "monitor.py"],
}

file_sizes = {  # size in KB
    "resume.pdf": 220, "notes.txt": 4, "ai_lab4.py": 6, "bfs_dfs.ipynb": 85,
    "network.csv": 340, "passwords_backup.txt": 12, "scan_results.json": 96,
    "report.docx": 150,
    "setup.exe": 5200, "lecture_video.mp4": 48000, "invoice.pdf": 90,
    "thesis_draft.docx": 1200,
    "keylogger_test.py": 14, "timetable.xlsx": 58, "policy.pdf": 310, "lab01.py": 3,
    "lab02.py": 4, "lab03.py": 5, "index.html": 12, "login.php": 8,
    "style.css": 15, "photo1.jpg": 820, "shell.php": 7, "brochure.pdf": 450,
    "access.log": 15000, "error.log": 800, "syslog": 2200, "auth.log": 640,
    "passwd": 3, "shadow": 2, "hosts": 1, "sshd_config": 4,
    "authorized_keys": 2, "backup_job": 1, "cleanup_job": 1, "session_a1.tmp": 1,
    ".hidden_miner": 3400, "scan.sh": 2, "monitor.py": 9,
}

links = [("alice", "shared"), ("shared", "www"), ("tmp", "home")]

# Give every file an empty list of children so the code treats all items the same way
tree = dict(file_system)
for children in file_system.values():
    for name in children:
        tree.setdefault(name, [])


def heading(text):
    print("\n" + "=" * 60)
    print(text)
    print("=" * 60)


def join_path(path, child):
    # Avoid a double slash when the parent is the root folder
    if path == "/":
        return "/" + child
    return path + "/" + child


# Part A: Walking the tree

# Recursive DFS that records the visiting order (links are ignored here)
def dfs_order(name, order):
    order.append(name)
    for child in tree[name]:
        dfs_order(child, order)
    return order


heading("Part A - DFS visiting order")
order = dfs_order("/", [])
print(order)
print("Total items visited:", len(order))


# Print the structure like the Linux "tree" command (4 spaces per level)
def print_tree(name, depth):
    print("    " * depth + name)
    for child in tree[name]:
        print_tree(child, depth + 1)


heading("Part A - Tree view")
print_tree("/", 0)


# Recursive function: the current path is passed down as a parameter.
# found collects (name, full_path, parent_folder) for every item.
def get_all_paths(name, path, parent, found):
    found.append((name, path, parent))
    for child in tree[name]:
        get_all_paths(child, join_path(path, child), name, found)
    return found


heading("Part A - Full path of every item")
all_items = get_all_paths("/", "/", None, [])
for name, path, parent in all_items:
    print(path)

# Folder and file names are unique here, so name -> path is safe to use
path_of = {name: path for name, path, parent in all_items}

# Part B: Finding threats

def is_suspicious(name, parent):
    if name not in file_sizes:          # it is a folder, not a file
        return False
    size = file_sizes[name]

    if name.endswith(".exe"):                                  # rule (a)
        return True
    if name.endswith(".php") and parent == "uploads":          # rule (b)
        return True
    if "password" in name or "keylogger" in name:              # rule (c)
        return True
    if name.startswith(".") and size > 1000:                   # rule (d)
        return True
    return False


# DFS that checks every item and keeps the suspicious ones in the order found
def find_suspicious(name, path, parent, found):
    if is_suspicious(name, parent):
        found.append((path, file_sizes[name]))
    for child in tree[name]:
        find_suspicious(child, join_path(path, child), name, found)
    return found


heading("Part B - Suspicious files (DFS order)")
suspicious_dfs = find_suspicious("/", "/", None, [])
for path, size in suspicious_dfs:
    print(path, "-", size, "KB")
print("Count:", len(suspicious_dfs))


# Total size of a folder = sum of everything below it (files return their own size)
def total_size(name):
    if name in file_sizes:
        return file_sizes[name]
    total = 0
    for child in tree[name]:
        total += total_size(child)
    return total


heading("Part B - Largest file and folder sizes")
biggest = max(file_sizes, key=file_sizes.get)
print("Largest file:", path_of[biggest], "-", file_sizes[biggest], "KB")

print("\n" + "Folder".ljust(16) + "Total size (KB)")
for folder in ["/", "home", "alice", "var", "www", "etc", "tmp", "opt"]:
    print(path_of[folder].ljust(16) + str(total_size(folder)))


# A folder is infected if any suspicious path starts with "<folder path>/"
def count_inside(folder):
    prefix = "/" if folder == "/" else path_of[folder] + "/"
    count = 0
    for bad_path, size in suspicious_dfs:
        if bad_path.startswith(prefix):
            count += 1
    return count


heading("Part B - Clean and infected folders")
clean_folders = []
infected_folders = []
for name, path, parent in all_items:
    if name in file_sizes:              # skip files, we only want folders
        continue
    count = count_inside(name)
    if count > 0:
        infected_folders.append((path, count))
    else:
        clean_folders.append(path)

print("Infected folders (contain at least one suspicious file):")
for path, count in infected_folders:
    print("  ", path.ljust(30), count, "suspicious file(s)")
print("\nClean folders (no suspicious files):")
for path in clean_folders:
    print("  ", path)


# Part C: BFS or DFS?

# BFS uses a queue (FIFO). Each entry remembers its path, parent and depth.
def bfs_walk(graph):
    queue = deque([("/", "/", None, 0)])
    result = []
    while queue:
        name, path, parent, depth = queue.popleft()
        result.append((name, path, parent, depth))
        for child in graph[name]:
            queue.append((child, join_path(path, child), name, depth + 1))
    return result


bfs_items = bfs_walk(tree)

heading("Part C - Suspicious files: DFS vs BFS")
suspicious_bfs = []
for name, path, parent, depth in bfs_items:
    if is_suspicious(name, parent):
        suspicious_bfs.append(path)

print("No.  " + "DFS finds".ljust(52) + "BFS finds")
for i in range(len(suspicious_bfs)):
    print((str(i + 1) + "    " + suspicious_dfs[i][0]).ljust(57) + suspicious_bfs[i])
print("\nDFS reaches first:", suspicious_dfs[0][0])
print("BFS reaches first:", suspicious_bfs[0])


# Count how many items sit at each depth level (depth 0 is "/")
def count_per_depth(graph):
    counts = {}
    for name, path, parent, depth in bfs_walk(graph):
        counts[depth] = counts.get(depth, 0) + 1
    return counts


heading("Part C - Items at each depth (BFS)")
counts = count_per_depth(tree)
for depth in sorted(counts):
    print("Depth", depth, ":", counts[depth], "items")
print("Total:", sum(counts.values()))

# Part D: Shortcuts and cycles

# Copy the tree, then add each symbolic link AFTER the real children of its folder
tree_links = {name: list(children) for name, children in tree.items()}
for source, target in links:
    tree_links[source].append(target)

# DFS without a visited set: it still finishes (the links do not make a loop here),
# but any folder reachable by more than one route gets scanned again and again.
heading("Part D - DFS without a visited set")
visit_count = {}


def dfs_no_visited(name):
    visit_count[name] = visit_count.get(name, 0) + 1
    for child in tree_links[name]:
        dfs_no_visited(child)


dfs_no_visited("/")
print("Total visits:", sum(visit_count.values()))
print("Distinct items:", len(visit_count))
print("Folders visited more than once:")
for name, times in visit_count.items():
    if times > 1 and name not in file_sizes:
        print("   ", name, "->", times, "times")


# DFS with a visited set: every item is processed only once
heading("Part D - DFS with a visited set")
visited = set()
visit_order = []
came_from = {"/": None}     # who discovered each item first


def dfs_visited(name):
    visited.add(name)
    visit_order.append(name)
    for child in tree_links[name]:
        if child not in visited:
            came_from[child] = name
            dfs_visited(child)


dfs_visited("/")
print("Total items visited:", len(visit_order))
print("Order:", visit_order)

print("\n/var/www was first reached from:", came_from["www"])
if came_from["www"] == "var":
    print("So it was reached through /var")
else:
    print("So it was reached through the symbolic link")

# Rebuild the DFS path to shell.php by walking back through came_from
dfs_path = []
node = "shell.php"
while node is not None:
    dfs_path.append(node)
    node = came_from[node]
dfs_path.reverse()


# BFS path to a goal: keep the whole path inside each queue entry
def bfs_path(goal):
    queue = deque([["/"]])
    seen = {"/"}
    while queue:
        path = queue.popleft()
        last = path[-1]
        if last == goal:
            return path
        for child in tree_links[last]:
            if child not in seen:
                seen.add(child)
                queue.append(path + [child])
    return None


bfs_shell = bfs_path("shell.php")

print("\nDFS path:", " -> ".join(dfs_path), "(", len(dfs_path) - 1, "hops )")
print("BFS path:", " -> ".join(bfs_shell), "(", len(bfs_shell) - 1, "hops )")
if len(bfs_shell) < len(dfs_path):
    print("Shorter path: BFS")
elif len(bfs_shell) > len(dfs_path):
    print("Shorter path: DFS")
else:
    print("Both paths are the same length")
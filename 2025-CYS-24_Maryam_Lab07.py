import ast

#  input and validation
def check_tree(tree):
    # returns "" if the tree is valid, otherwise an error message
    if type(tree) != list or len(tree) == 0:
        return "the input must be a non-empty list."
    for node in tree:
        if type(node) != list or len(node) == 0:
            return "every item must be a non-empty list."
        for value in node:
            if type(value) != int and type(value) != float:
                return "every leaf must be a number."
    return ""

def read_tree():
    # keeps asking until the tree is valid; returns None if user types quit
    while True:
        text = input("Enter list in list (type quit to stop): ")
        if text.strip().lower() == "quit":
            return None
        try:
            tree = ast.literal_eval(text)
        except Exception:
            print("Error: not a valid list. Check brackets and commas.")
            continue
        message = check_tree(tree)
        if message == "":
            return tree
        print("Error:", message)


# ---------- Task A: Minimax ----------
def minimax(tree):
    min_values = []
    for node in tree:
        min_values.append(min(node))      # MIN level
    best = max(min_values)                # MAX level
    return min_values, best

def best_branch(min_values, best):
    # first branch whose value equals the best (ties -> first one)
    for i in range(len(min_values)):
        if min_values[i] == best:
            return i + 1


# Task B: Alpha-Beta
def alpha_beta(tree):
    alpha = float("-inf")
    checked = 0
    pruned = []            # list of (branch number, leaf value)
    move = 1               # branch that gave the current alpha
    for i in range(len(tree)):
        node = tree[i]
        beta = float("inf")                       # reset for every MIN node
        for j in range(len(node)):
            checked = checked + 1
            if node[j] < beta:
                beta = node[j]
            if beta <= alpha:                     # pruning rule
                for k in range(j + 1, len(node)): # remaining leaves are skipped
                    pruned.append((i + 1, node[k]))
                break
        if beta > alpha:                          # update alpha after the node
            alpha = beta
            move = i + 1
        print("  Alpha after Branch", i + 1, ":", alpha)
    return alpha, checked, pruned, move


#  solve one tree with both methods 
def solve(tree):
    total = 0
    for node in tree:
        total = total + len(node)

    print("\n--- Minimax ---")
    min_values, mm_best = minimax(tree)
    for i in range(len(min_values)):
        print("  MIN value of Branch", i + 1, ":", min_values[i])
    print("  Best value for MAX:", mm_best)
    mm_move = best_branch(min_values, mm_best)
    print("  MAX should choose Branch", mm_move)
    print("  Leaves checked by Minimax:", total, "(all of them)")

    print("--- Alpha-Beta ---")
    ab_best, checked, pruned, ab_move = alpha_beta(tree)
    saved = (total - checked) / total * 100

    print("\nMinimax answer              :", mm_best)
    print("Alpha-Beta answer           :", ab_best)
    print("Leaves checked (Minimax)    :", total)
    print("Leaves checked (Alpha-Beta) :", checked, "(" + str(round(saved, 1)) + " % saved)")
    if len(pruned) == 0:
        print("Pruned leaves               : none")
    else:
        text = ""
        for p in pruned:
            text = text + "Branch " + str(p[0]) + " value " + str(p[1]) + "; "
        print("Pruned leaves               :", text)
    print("Best move for MAX           : Branch", ab_move)
    if mm_best == ab_best and mm_move == ab_move:
        print("Result                      : Both methods agree")
    else:
        print("Result                      : ERROR - methods differ, check the code!")


#  Task C: test trees (for the report)
tests = [
    [[3, 12, 8], [2, 4, 6], [14, 5, 2]],
    [[5, 6], [7, 4, 5], [3]],
    [[2, 4, 6], [3, 12, 8], [14, 5, 2]],
    [[9, 8, 7], [1, 2, 3], [2, 5, 6]],
    [[-3, 5], [-1, -4], [0, 2]],
    [[7]],
    [[1, 2], []],                                  # invalid: empty inner list
    [[6, 9, 7], [4, 8, 3], [5, 2, 9], [7, 6, 8]],  # my tree: 4 branches
    [[1, 2, 3], [2, 3, 4], [3, 4, 5]],             # my tree: nothing is pruned
    [[8, 3, 5], [6, 9, 2], [4, 7, 1]],             # extra analysis 1
]
for t in tests:
    print("=" * 60)
    print("Tree:", t)
    message = check_tree(t)
    if message != "":
        print("Error:", message)
    else:
        solve(t)


# Main program: keep asking until the user types quit 
while True:
    tree = read_tree()
    if tree is None:
        print("Goodbye!")
        break
    solve(tree)
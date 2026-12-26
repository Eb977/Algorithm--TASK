"""المحاضرة 6: Informed Search - Greedy Best-First و A* (جراف المحاضرة + لعبة 8-puzzle)."""
import csv
import heapq
import random
import time
from itertools import count
from pathlib import Path

HERE = Path(__file__).parent

# ------------------------------------------------------------------
# الجزء 1: جراف المحاضرة (S, A, B, C, D, G)
# ------------------------------------------------------------------
GRAPH = {
    "S": [("A", 2), ("B", 2)],
    "A": [("S", 2), ("C", 2)],
    "B": [("S", 2), ("D", 4)],
    "C": [("A", 2), ("G", 3)],
    "D": [("B", 4), ("G", 5)],
    "G": [("C", 3), ("D", 5)],
}
H = {"S": 5, "A": 4, "B": 3, "C": 3, "D": 2, "G": 0}
H_STAR = {"S": 7, "A": 5, "B": 9, "C": 3, "D": 5, "G": 0}


def build_path(parent, node):
    path = []
    while node is not None:
        path.append(node)
        node = parent[node]
    return path[::-1]


def path_cost(graph, path):
    return sum(dict(graph[a])[b] for a, b in zip(path, path[1:]))


def greedy_graph(graph, h, start, goal):
    """Greedy: الأولوية = h(n) بس. ترجع (المسار، التكلفة، عدد العقد المسحوبة)."""
    order = count()
    frontier = [(h[start], next(order), start)]
    parent = {start: None}
    expanded, popped = set(), 0
    while frontier:
        _, _, n = heapq.heappop(frontier)
        popped += 1
        if n == goal:
            path = build_path(parent, n)
            return path, path_cost(graph, path), popped
        expanded.add(n)
        for m, _cost in graph[n]:
            if m not in expanded and m not in parent:
                parent[m] = n
                heapq.heappush(frontier, (h[m], next(order), m))
    return None, None, popped


def astar_graph(graph, h, start, goal):
    """A*: الأولوية = g(n) + h(n). بنفحص الهدف وقت السحب مش وقت التوليد."""
    order = count()
    g = {start: 0}
    parent = {start: None}
    frontier = [(h[start], next(order), start)]
    popped = 0
    while frontier:
        f, _, n = heapq.heappop(frontier)
        if f > g[n] + h[n]:  # نسخة قديمة اتحدّثت بعدها بطريق أرخص
            continue
        popped += 1
        if n == goal:
            path = build_path(parent, n)
            return path, g[n], popped
        for m, cost in graph[n]:
            new_g = g[n] + cost
            if m not in g or new_g < g[m]:
                g[m] = new_g
                parent[m] = n
                heapq.heappush(frontier, (new_g + h[m], next(order), m))
    return None, None, popped


# ------------------------------------------------------------------
# الجزء 2: لعبة 8-puzzle  (0 = الفراغ)
# ------------------------------------------------------------------
GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
LECTURE_START = (2, 5, 3, 1, 7, 6, 4, 8, 0)  # الحالة اللي في المحاضرة، الحل الأمثل = 8 حركات


def neighbors(state):
    """كل الحالات الناتجة من تحريك الفراغ: ركن 2، حرف 3، منتصف 4."""
    i = state.index(0)
    r, c = divmod(i, 3)
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            j = nr * 3 + nc
            s = list(state)
            s[i], s[j] = s[j], s[i]
            yield tuple(s)


def h_zero(state):
    return 0


def h_misplaced(state):
    """h1: عدد المربعات (1 لـ 8) اللي مش في مكانها. الفراغ مش بيتعد."""
    return sum(1 for i, t in enumerate(state) if t and t != GOAL[i])


def h_hamming_with_blank(state):
    """Hamming على الـ 9 خانات بما فيهم الفراغ. مش admissible."""
    return sum(1 for i, t in enumerate(state) if t != GOAL[i])


def h_manhattan(state):
    """h2: مجموع (فرق الصفوف + فرق الأعمدة) لكل مربع."""
    total = 0
    for i, t in enumerate(state):
        if t:
            r, c = divmod(i, 3)
            gr, gc = divmod(t - 1, 3)
            total += abs(r - gr) + abs(c - gc)
    return total


def is_solvable(state):
    tiles = [t for t in state if t]
    inversions = sum(1 for i in range(8) for j in range(i + 1, 8) if tiles[i] > tiles[j])
    return inversions % 2 == 0


def solve(start, h, mode="astar"):
    """
    بحث best-first على الـ 8-puzzle.
    mode = "greedy"  -> الأولوية h
    mode = "astar"   -> الأولوية g + h   (مع h_zero بيبقى UCS)
    ترجع (قايمة الحالات من البداية للهدف، عدد الحالات اللي اتسحبت من الـ frontier).
    """
    order = count()
    g = {start: 0}
    parent = {start: None}
    key = (lambda s, gs: h(s)) if mode == "greedy" else (lambda s, gs: gs + h(s))
    frontier = [(key(start, 0), next(order), start)]
    done = set()
    expanded = 0
    while frontier:
        _, _, n = heapq.heappop(frontier)
        if n in done:
            continue
        expanded += 1  # بنعد كل حالة اتسحبت من الـ frontier (بما فيها الهدف) زي المحاضرة
        if n == GOAL:
            return build_path(parent, n), expanded
        done.add(n)
        for m in neighbors(n):
            new_g = g[n] + 1
            if mode == "greedy":
                if m in parent:
                    continue
            elif m in g and new_g >= g[m]:
                continue
            g[m] = new_g
            parent[m] = n
            heapq.heappush(frontier, (key(m, new_g), next(order), m))
    return None, expanded


def scramble(moves, rng):
    """خلط الحالة بحركات عشوائية من الهدف (الناتج دايمًا قابل للحل)."""
    state, prev = GOAL, None
    for _ in range(moves):
        options = [s for s in neighbors(state) if s != prev]
        prev, state = state, rng.choice(options)
    return state


ALGORITHMS = {
    "UCS (h=0)": (h_zero, "astar"),
    "Greedy h1": (h_misplaced, "greedy"),
    "A* h1": (h_misplaced, "astar"),
    "A* h2": (h_manhattan, "astar"),
}


# ------------------------------------------------------------------
# حفظ النتايج والرسم
# ------------------------------------------------------------------
def save_csv(header, rows):
    with open(HERE / "lecture6_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def save_plot(depths, expanded, times):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    for name in expanded:
        ax1.plot(depths, expanded[name], "o-", label=name)
        ax2.plot(depths, times[name], "o-", label=name)
    ax1.set_title("States expanded (average)")
    ax1.set_ylabel("expanded states")
    ax2.set_title("Running time (average)")
    ax2.set_ylabel("time (ms)")
    for ax in (ax1, ax2):
        ax.set_yscale("log")
        ax.set_xlabel("scramble moves")
        ax.legend()
        ax.grid(True, alpha=0.3)
    fig.suptitle("8-puzzle: Greedy vs A* vs blind search")
    fig.tight_layout()
    fig.savefig(HERE / "lecture6_running_time_analysis.png", dpi=120)
    plt.close(fig)


def show_board(state):
    return " / ".join(" ".join(str(t) if t else "_" for t in state[i:i + 3]) for i in (0, 3, 6))


def main():
    # --- 1) جراف المحاضرة ---
    print("== Graph example ==")
    for name, func in (("Greedy", greedy_graph), ("A*", astar_graph)):
        path, cost, popped = func(GRAPH, H, "S", "G")
        print(f"{name}: path={'-'.join(path)} cost={cost} popped={popped}")

    # --- 2) تمرين 2 في آخر المحاضرة: h(D) = 0 ---
    h_d0 = dict(H, D=0)
    print("\n== Practice 2: h(D) = 0 (still admissible: 0 <= h*(D) = 5) ==")
    assert all(h_d0[n] <= H_STAR[n] for n in H)
    for name, func in (("Greedy", greedy_graph), ("A*", astar_graph)):
        path, cost, popped = func(GRAPH, h_d0, "S", "G")
        print(f"{name}: path={'-'.join(path)} cost={cost} popped={popped}")

    # --- 3) تمرين 1 و 3 ---
    board = (1, 2, 3, 4, 6, 0, 7, 5, 8)
    print(f"\n== Practice 1: {show_board(board)} ==")
    print(f"h1 = {h_misplaced(board)}, h2 = {h_manhattan(board)}")
    near_goal = (1, 2, 3, 4, 5, 6, 7, 0, 8)
    print(f"Practice 3: Hamming with blank = {h_hamming_with_blank(near_goal)} but true cost = 1 "
          f"-> not admissible; h1 = {h_misplaced(near_goal)}")

    # --- 4) حالة المحاضرة على الـ 8-puzzle ---
    print(f"\n== Lecture start state: {show_board(LECTURE_START)} ==")
    for name, (h, mode) in ALGORITHMS.items():
        path, expanded = solve(LECTURE_START, h, mode)
        print(f"{name:10s}: moves={len(path) - 1:2d} expanded={expanded}")

    # --- 5) التجربة: متوسط على حالات عشوائية ---
    rng = random.Random(6)
    depths = (6, 10, 14, 18, 22)
    instances = 15
    rows, expanded_plot, times_plot = [], {n: [] for n in ALGORITHMS}, {n: [] for n in ALGORITHMS}
    print("\n== Experiment (average over", instances, "random states per row) ==")
    for d in depths:
        states = [scramble(d, rng) for _ in range(instances)]
        for name, (h, mode) in ALGORITHMS.items():
            tot_exp = tot_len = 0
            start = time.perf_counter()
            for s in states:
                path, exp = solve(s, h, mode)
                tot_exp += exp
                tot_len += len(path) - 1
            ms = (time.perf_counter() - start) * 1000 / instances
            row = [d, name, round(tot_exp / instances, 1), round(tot_len / instances, 2), round(ms, 3)]
            rows.append(row)
            expanded_plot[name].append(row[2])
            times_plot[name].append(row[4])
            print(row)
    save_csv(["scramble_moves", "algorithm", "avg_expanded", "avg_solution_moves", "avg_ms"], rows)
    save_plot(depths, expanded_plot, times_plot)
    print("Saved lecture6_results.csv and lecture6_running_time_analysis.png")


if __name__ == "__main__":
    main()

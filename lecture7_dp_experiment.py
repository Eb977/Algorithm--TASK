"""المحاضرة 7: Dynamic Programming - Fibonacci, Stairs, Coin Change, Knapsack, Grid Path, Edit Distance, LCS.
التجربة بتقارن حل الـ DP بالحل العادي (naive recursion) وبالـ Greedy في Coin Change."""
import csv
import random
import time
from pathlib import Path

HERE = Path(__file__).parent


# ------------------------------------------------------------------
# 1) Fibonacci
# ------------------------------------------------------------------
def fib_naive(n, counter=None):
    """recursion عادي. counter[0] بيعد الاستدعاءات."""
    if counter is not None:
        counter[0] += 1
    if n <= 1:
        return n
    return fib_naive(n - 1, counter) + fib_naive(n - 2, counter)


def fib_memo(n, memo=None):
    """Top-down: recursion + قاموس memo."""
    if memo is None:
        memo = {}
    if n <= 1:
        return n
    if n not in memo:
        memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo)
    return memo[n]


def fib_tab(n):
    """Bottom-up: لوب بيملا جدول dp."""
    dp = [0, 1] + [0] * max(0, n - 1)
    for i in range(2, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n]


def fib_const(n):
    """نفس الفكرة بمتغيرين بس: ذاكرة O(1)."""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


# ------------------------------------------------------------------
# 2) Climbing Stairs: dp[i] = dp[i-1] + dp[i-2]
# ------------------------------------------------------------------
def climb_stairs(n):
    if n <= 2:
        return n
    prev, cur = 1, 2  # dp[1], dp[2]
    for _ in range(3, n + 1):
        prev, cur = cur, prev + cur
    return cur


def climb_stairs_table(n):
    dp = [0, 1, 2] + [0] * max(0, n - 2)
    for i in range(3, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[1:n + 1]


# ------------------------------------------------------------------
# 3) Coin Change: dp[i] = 1 + min(dp[i - c])
# ------------------------------------------------------------------
def coin_change(coins, amount):
    """ترجع (أقل عدد عملات، العملات المستخدمة). لو مستحيل: (None, [])."""
    INF = float("inf")
    dp = [0] + [INF] * amount
    choice = [0] * (amount + 1)
    for i in range(1, amount + 1):
        for c in coins:
            if c <= i and dp[i - c] + 1 < dp[i]:
                dp[i] = dp[i - c] + 1
                choice[i] = c
    if dp[amount] == INF:
        return None, []
    used, i = [], amount
    while i > 0:
        used.append(choice[i])
        i -= choice[i]
    return dp[amount], used


def coin_change_greedy(coins, amount):
    """Greedy: أكبر عملة الأول. مش دايمًا أمثل."""
    count_, used = 0, []
    for c in sorted(coins, reverse=True):
        while amount >= c:
            amount -= c
            count_ += 1
            used.append(c)
    return (count_, used) if amount == 0 else (None, [])


def coin_change_naive(coins, amount, counter=None):
    """recursion من غير memo. بيتفرع كتير ومحتاج وقت أسي."""
    if counter is not None:
        counter[0] += 1
    if amount == 0:
        return 0
    best = float("inf")
    for c in coins:
        if c <= amount:
            best = min(best, 1 + coin_change_naive(coins, amount - c, counter))
    return best


# ------------------------------------------------------------------
# 4) 0/1 Knapsack
# ------------------------------------------------------------------
def knapsack(weights, values, cap):
    """ترجع (أكبر قيمة، أرقام الأغراض المتاخدة) بالجدول dp[i][c]."""
    n = len(weights)
    dp = [[0] * (cap + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for c in range(cap + 1):
            dp[i][c] = dp[i - 1][c]  # نسيب الغرض
            if weights[i - 1] <= c:  # أو ناخده
                dp[i][c] = max(dp[i][c], values[i - 1] + dp[i - 1][c - weights[i - 1]])
    chosen, c = [], cap
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:  # القيمة اتغيرت عند الصف ده يعني الغرض اتاخد
            chosen.append(i - 1)
            c -= weights[i - 1]
    return dp[n][cap], sorted(chosen)


def knapsack_brute(weights, values, cap):
    """تجربة كل التركيبات (2^n). للمقارنة وللاختبار."""
    n, best = len(weights), 0
    for mask in range(1 << n):
        w = sum(weights[i] for i in range(n) if mask >> i & 1)
        if w <= cap:
            best = max(best, sum(values[i] for i in range(n) if mask >> i & 1))
    return best


# ------------------------------------------------------------------
# 5) Grid Path (يمين أو لأسفل بس)
# ------------------------------------------------------------------
def grid_path(grid):
    """ترجع (أقل تكلفة، المسار كقايمة (صف، عمود))."""
    rows, cols = len(grid), len(grid[0])
    dp = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if r == 0 and c == 0:
                dp[r][c] = grid[r][c]
            elif r == 0:
                dp[r][c] = grid[r][c] + dp[r][c - 1]
            elif c == 0:
                dp[r][c] = grid[r][c] + dp[r - 1][c]
            else:
                dp[r][c] = grid[r][c] + min(dp[r - 1][c], dp[r][c - 1])
    path, r, c = [(rows - 1, cols - 1)], rows - 1, cols - 1
    while (r, c) != (0, 0):
        if r == 0:
            c -= 1
        elif c == 0:
            r -= 1
        elif dp[r - 1][c] <= dp[r][c - 1]:
            r -= 1
        else:
            c -= 1
        path.append((r, c))
    return dp[-1][-1], path[::-1]


# ------------------------------------------------------------------
# 6) Edit Distance و LCS
# ------------------------------------------------------------------
def edit_distance(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i  # حذف
    for j in range(n + 1):
        dp[0][j] = j  # إضافة
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j],      # delete
                                   dp[i][j - 1],      # insert
                                   dp[i - 1][j - 1])  # replace
    return dp[m][n]


def edit_distance_naive(a, b, counter=None):
    if counter is not None:
        counter[0] += 1
    if not a:
        return len(b)
    if not b:
        return len(a)
    if a[-1] == b[-1]:
        return edit_distance_naive(a[:-1], b[:-1], counter)
    return 1 + min(edit_distance_naive(a[:-1], b, counter),
                   edit_distance_naive(a, b[:-1], counter),
                   edit_distance_naive(a[:-1], b[:-1], counter))


def lcs(a, b):
    """ترجع (طول أطول تسلسل مشترك، التسلسل نفسه)."""
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    out, i, j = [], m, n
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            i, j = i - 1, j - 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return dp[m][n], "".join(reversed(out))


# ------------------------------------------------------------------
# قياس الوقت وحفظ النتايج
# ------------------------------------------------------------------
def time_ms(func, *args, repeat=1):
    start = time.perf_counter()
    for _ in range(repeat):
        func(*args)
    return (time.perf_counter() - start) * 1000 / repeat


def save_csv(header, rows):
    with open(HERE / "lecture7_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def save_plot(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    problems = [("Fibonacci", "n"), ("Coin Change", "amount"), ("Edit Distance", "string length")]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    for ax, (name, xlabel) in zip(axes, problems):
        data = [r for r in rows if r[0] == name]
        xs = [r[1] for r in data]
        ax.plot(xs, [r[4] for r in data], "o-", label="naive recursion")
        ax.plot(xs, [r[5] for r in data], "s-", label="DP")
        ax.set_yscale("log")
        ax.set_title(name)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("time (ms)")
        ax.legend()
        ax.grid(True, alpha=0.3)
    fig.suptitle("Dynamic Programming vs naive recursion")
    fig.tight_layout()
    fig.savefig(HERE / "lecture7_running_time_analysis.png", dpi=120)
    plt.close(fig)


def main():
    # --- أمثلة المحاضرة ---
    print("Fibonacci F(0..6):", [fib_tab(i) for i in range(7)])
    print("Stairs table 1..6:", climb_stairs_table(6), "| ways(7) =", climb_stairs(7))
    print("Coins {1,3,4}, amount 6: DP", coin_change([1, 3, 4], 6),
          "| greedy", coin_change_greedy([1, 3, 4], 6))
    print("Coins {1,5,6}, amount 10: DP", coin_change([1, 5, 6], 10),
          "| greedy", coin_change_greedy([1, 5, 6], 10))
    print("Knapsack cap 5, A(2,3) B(3,4) C(4,5):", knapsack([2, 3, 4], [3, 4, 5], 5))
    print("Grid path:", grid_path([[1, 3, 1], [1, 5, 1], [4, 2, 1]]))
    print("Edit distance cat->cut:", edit_distance("cat", "cut"),
          "| kitten->sitting:", edit_distance("kitten", "sitting"))
    print("LCS ABCD / ACD:", lcs("ABCD", "ACD"))

    # --- كام مرة Greedy بيغلط في Coin Change؟ ---
    coins = [1, 3, 4]
    wrong = sum(1 for a in range(1, 101) if coin_change_greedy(coins, a)[0] != coin_change(coins, a)[0])
    print(f"Greedy is wrong for {wrong} of the amounts 1..100 with coins {coins}")

    # --- التجربة: naive مقابل DP ---
    rng = random.Random(7)
    rows = []  # problem, size, naive_calls, dp_steps, naive_ms, dp_ms

    for n in (10, 15, 20, 25, 30):
        counter = [0]
        fib_naive(n, counter)
        naive_ms = time_ms(fib_naive, n)
        dp_ms = time_ms(fib_tab, n, repeat=2000)
        assert fib_naive(n) == fib_memo(n) == fib_tab(n) == fib_const(n)
        rows.append(["Fibonacci", n, counter[0], n, round(naive_ms, 4), round(dp_ms, 5)])

    for amount in (10, 15, 20, 25, 28):
        counter = [0]
        coin_change_naive([1, 3, 4], amount, counter)
        naive_ms = time_ms(coin_change_naive, [1, 3, 4], amount)
        dp_ms = time_ms(coin_change, [1, 3, 4], amount, repeat=1000)
        assert coin_change_naive([1, 3, 4], amount) == coin_change([1, 3, 4], amount)[0]
        rows.append(["Coin Change", amount, counter[0], amount * 3, round(naive_ms, 4), round(dp_ms, 5)])

    for length in (4, 5, 6, 7, 8):
        a = "".join(rng.choices("abcd", k=length))
        b = "".join(rng.choices("abcd", k=length))
        counter = [0]
        edit_distance_naive(a, b, counter)
        naive_ms = time_ms(edit_distance_naive, a, b)
        dp_ms = time_ms(edit_distance, a, b, repeat=1000)
        assert edit_distance_naive(a, b) == edit_distance(a, b)
        rows.append(["Edit Distance", length, counter[0], length * length, round(naive_ms, 4), round(dp_ms, 5)])

    for r in rows:
        print(r)
    save_csv(["problem", "size", "naive_calls", "dp_steps", "naive_ms", "dp_ms"], rows)
    save_plot(rows)
    print("Saved lecture7_results.csv and lecture7_running_time_analysis.png")


if __name__ == "__main__":
    main()

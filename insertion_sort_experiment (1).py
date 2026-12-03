import random
import time
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def insertion_sort(a):
    """Sorts a in place. Returns (comparisons, shifts)."""
    comparisons = shifts = 0
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if a[j] > key:
                a[j + 1] = a[j]
                shifts += 1
                j -= 1
            else:
                break
        a[j + 1] = key
    return comparisons, shifts


def merge_sort(a):
    """Returns (sorted_list, comparisons)."""
    if len(a) <= 1:
        return a, 0
    mid = len(a) // 2
    left, cl = merge_sort(a[:mid])
    right, cr = merge_sort(a[mid:])
    out, i, j, c = [], 0, 0, 0
    while i < len(left) and j < len(right):
        c += 1
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out, cl + cr + c


def make_input(kind, n):
    if kind == "sorted":
        return list(range(n))
    if kind == "reverse":
        return list(range(n, 0, -1))
    return random.sample(range(n * 10), n)


def timeit(fn, data, repeats):
    best = float("inf")
    for _ in range(repeats):
        d = data[:]
        t = time.perf_counter()
        fn(d)
        best = min(best, time.perf_counter() - t)
    return best


random.seed(42)
sizes = [100, 250, 500, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000]
kinds = ["sorted", "reverse", "random"]
res = {"sizes": sizes}

for k in kinds:
    res[k] = {"time": [], "comp": [], "shifts": []}
    for n in sizes:
        data = make_input(k, n)
        if k == "random":  # average of 5 random inputs
            ts, cs, ss = [], [], []
            for _ in range(5):
                d = make_input(k, n)
                ts.append(timeit(insertion_sort, d, 1))
                c, s = insertion_sort(d[:])
                cs.append(c); ss.append(s)
            t, c, s = sum(ts)/5, sum(cs)/5, sum(ss)/5
        else:
            t = timeit(insertion_sort, data, 3)
            c, s = insertion_sort(data[:])
        res[k]["time"].append(t)
        res[k]["comp"].append(c)
        res[k]["shifts"].append(s)

# merge sort on random input
res["merge"] = {"time": [], "comp": []}
for n in sizes:
    d = make_input("random", n)
    res["merge"]["time"].append(timeit(lambda x: merge_sort(x), d, 3))
    res["merge"]["comp"].append(merge_sort(d)[1])

json.dump(res, open("results.json", "w"), indent=1)

# ---- plots ----
colors = {"sorted": "#16a34a", "reverse": "#dc2626", "random": "#2563eb"}
fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))

# (a) running time
for k in kinds:
    ax[0].plot(sizes, [t * 1000 for t in res[k]["time"]], "o-", ms=4,
               color=colors[k], label=k)
ax[0].set_title("(a) Running time vs n"); ax[0].set_xlabel("n")
ax[0].set_ylabel("time (ms)"); ax[0].legend(); ax[0].grid(alpha=.3)

# (b) fit against O(n) and O(n^2): scale reference curves to the last point
n_arr = sizes
for k, ref in [("sorted", "n"), ("reverse", "n2")]:
    pass
last = len(sizes) - 1
sc_lin = res["sorted"]["time"][last] / sizes[last]
sc_quad = res["reverse"]["time"][last] / sizes[last] ** 2
for k in kinds:
    ax[1].plot(sizes, [t * 1000 for t in res[k]["time"]], "o", ms=4,
               color=colors[k], label=k)
ax[1].plot(sizes, [sc_lin * n * 1000 for n in sizes], "--", color="#16a34a",
           label="c·n  (O(n))")
ax[1].plot(sizes, [sc_quad * n * n * 1000 for n in sizes], "--", color="#dc2626",
           label="c·n²  (O(n²))")
ax[1].set_yscale("log"); ax[1].set_xscale("log")
ax[1].set_title("(b) Measured vs O(n), O(n²) (log-log)")
ax[1].set_xlabel("n"); ax[1].set_ylabel("time (ms)")
ax[1].legend(fontsize=8); ax[1].grid(alpha=.3, which="both")

# (c) vs merge sort (random)
ax[2].plot(sizes, [t * 1000 for t in res["random"]["time"]], "o-", ms=4,
           color="#2563eb", label="insertion (random)")
ax[2].plot(sizes, [t * 1000 for t in res["merge"]["time"]], "s-", ms=4,
           color="#9333ea", label="merge sort (random)")
ax[2].set_title("(c) Insertion sort vs merge sort"); ax[2].set_xlabel("n")
ax[2].set_ylabel("time (ms)"); ax[2].legend(); ax[2].grid(alpha=.3)

plt.tight_layout()
plt.savefig("plot.png", dpi=160)

# summary
print("n, sorted comp/shifts, reverse comp/shifts, random comp/shifts, merge comp")
for i, n in enumerate(sizes):
    print(n, res["sorted"]["comp"][i], res["sorted"]["shifts"][i],
          res["reverse"]["comp"][i], res["reverse"]["shifts"][i],
          int(res["random"]["comp"][i]), int(res["random"]["shifts"][i]),
          res["merge"]["comp"][i])
print("time at 5000 ms:",
      {k: round(res[k]["time"][-1] * 1000, 2) for k in kinds + ["merge"]})

# log-log slopes
import math
for k in kinds:
    s = (math.log(res[k]["time"][-1]) - math.log(res[k]["time"][0])) / \
        (math.log(sizes[-1]) - math.log(sizes[0]))
    print("slope", k, round(s, 2))

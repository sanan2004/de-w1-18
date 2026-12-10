"""Step 3: pandas-siz, generator ilə sətir-sətir emal + tracemalloc."""
import csv, json, sys, time, tracemalloc
from collections import defaultdict

def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)

def parse_amount(s):
    # Səbəb: ~0.3% sətirdə onluq ayırıcı vergüldür ("12,5"); csv modulu onu dırnaqlayıb saxlayıb.
    return float(s.replace(",", "."))

def aggregate(path):
    tot = defaultdict(float); comma = bad = 0
    for r in rows(path):
        s = r["amount"]
        if "," in s:
            comma += 1
        try:
            a = parse_amount(s)
        except ValueError:
            bad += 1; continue
        tot[(r["category"], r["store"])] += a
    return tot, comma, bad

def naive(path):
    n = 0
    for r in rows(path):
        try: float(r["amount"])
        except ValueError: n += 1
    return n

if __name__ == "__main__":
    p = sys.argv[1]
    print("float() ilə çevrilməyən (naiv):", naive(p))
    tracemalloc.start(); t = time.perf_counter()
    tot, comma, bad = aggregate(p)
    dt = time.perf_counter() - t; peak = tracemalloc.get_traced_memory()[1] / 1e6
    print(f"vergüllü amount: {comma}, emal olunmayan: {bad}, vaxt {dt:.2f}s, peak {peak:.2f} MB")
    out = {f"{c}|{s}": round(v, 2) for (c, s), v in sorted(tot.items())}
    json.dump(out, open("agg_stream.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("qrup sayı:", len(out), "ümumi:", round(sum(tot.values()), 2))

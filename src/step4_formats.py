"""Step 4: JSONL / Parquet snappy / Parquet zstd — ölçü və müddətlər (3 ölçmənin ortası)."""
import os, statistics as st, sys, time
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq

src = sys.argv[1]
df = pd.read_csv(src, dtype={"amount": str})
df["amount"] = df["amount"].str.replace(",", ".").astype(float)
df["sold_at"] = pd.to_datetime(df["sold_at"])
tbl = pa.Table.from_pandas(df, preserve_index=False)

def med(fn):
    ts = []
    for _ in range(3):
        t = time.perf_counter(); fn(); ts.append(time.perf_counter() - t)
    return st.median(ts)

fmts = {
  "csv": (src, None, lambda: pd.read_csv(src), lambda: pd.read_csv(src, usecols=["amount"])),
  "jsonl": ("sales_18.jsonl", lambda p: df.to_json(p, orient="records", lines=True, date_format="iso", force_ascii=False),
            lambda: pd.read_json("sales_18.jsonl", lines=True), lambda: pd.read_json("sales_18.jsonl", lines=True)["amount"]),
}
for c in ("snappy", "zstd"):
    p = f"sales_18_{c}.parquet"
    fmts[f"parquet-{c}"] = (p, (lambda p, c=c: pq.write_table(tbl, p, compression=c)),
                            (lambda p=p: pq.read_table(p)), (lambda p=p: pq.read_table(p, columns=["amount"])))
print("| format | MB | write s | full read s | amount-only s |\n|---|---|---|---|---|")
for name, (path, w, rf, ra) in fmts.items():
    wt = med(lambda: w(path)) if w else float("nan")
    print(f"| {name} | {os.path.getsize(path)/1e6:.1f} | {wt:.2f} | {med(rf):.2f} | {med(ra):.2f} |")

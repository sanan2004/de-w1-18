"""Step 5: eyni aqreqasiya — generator, pandas chunksize, DuckDB. Müddət + peak yaddaş (ayrı proses)."""
import json, sys, time, tracemalloc, subprocess
import pandas as pd, duckdb
P = "sales_18.csv"

def m_pandas():
    tot = {}
    for ch in pd.read_csv(P, dtype={"amount": str}, chunksize=100_000):
        ch["amount"] = ch["amount"].str.replace(",", ".").astype(float)
        for k, v in ch.groupby(["category", "store"])["amount"].sum().items():
            tot[k] = tot.get(k, 0.0) + v
    return tot

def m_duck():
    q = """SELECT category, store, SUM(CAST(REPLACE(amount, ',', '.') AS DOUBLE))
           FROM read_csv(?, columns={'id':'BIGINT','category':'VARCHAR','store':'VARCHAR','amount':'VARCHAR','sold_at':'DATE'}, header=true)
           GROUP BY 1,2"""
    return {(c, s): v for c, s, v in duckdb.execute(q, [P]).fetchall()}

def m_gen():
    sys.path.insert(0, "src"); from step3_stream import aggregate
    return aggregate(P)[0]

if __name__ == "__main__":
    name = sys.argv[1]
    if name == "all":
        res = {}
        for n in ("gen", "pandas", "duckdb"):
            out = subprocess.run([sys.executable, __file__, n], capture_output=True, text=True, encoding="utf-8").stdout
            res[n] = json.loads(out.strip().splitlines()[-1])
            print(f"{n}: {res[n]['t']:.2f}s, peak(tracemalloc) {res[n]['mb']:.1f} MB, RSS {res[n]['rss']:.0f} MB, total {res[n]['sum']}")
        keys = set(res["gen"]["d"]); 
        for n in ("pandas", "duckdb"):
            diff = max(abs(res["gen"]["d"][k] - res[n]["d"][k]) for k in keys)
            print(f"max |gen - {n}| = {diff:.2e}; qrup sayı {len(res[n]['d'])}")
    else:
        import psutil, os
        tracemalloc.start(); t = time.perf_counter()
        d = {"gen": m_gen, "pandas": m_pandas, "duckdb": m_duck}[name]()
        t = time.perf_counter() - t
        print(json.dumps({"t": t, "mb": tracemalloc.get_traced_memory()[1]/1e6,
                          "rss": psutil.Process(os.getpid()).memory_info().rss/1e6,
                          "sum": round(sum(d.values()), 2), "d": {f"{k[0]}|{k[1]}": v for k, v in d.items()}}))

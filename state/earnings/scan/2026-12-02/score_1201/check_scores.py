#!/usr/bin/env python3
"""Independent arithmetic check of scores.json: recomputes every row from its own legs block."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "scores.json")))
bad, n = [], 0
def k(x, cp): return f"{x:g}{cp}"
for sym, nm in d["names"].items():
    L, st = nm["legs"], nm["stock"]
    b0 = nm["body_at_close"]
    strad = L[k(b0, "C")]["entry"] + L[k(b0, "P")]["entry"]
    if abs(strad - nm["straddle_entry"]) > 1e-6: bad.append(f"{sym} straddle")
    for r in nm["rows"]:
        n += 1
        pw, b, cw = r["strikes"]
        legs = [L[k(b, "C")], L[k(b, "P")], L[k(pw, "P")], L[k(cw, "C")]]
        sgn = [1, 1, -1, -1]
        cr = sum(s * l["entry"] for s, l in zip(sgn, legs))
        xo = sum(s * l["exit_open"] for s, l in zip(sgn, legs))
        xc = sum(s * l["exit_close"] for s, l in zip(sgn, legs))
        w = max(b - pw, cw - b)
        pm = round((cr - xo) * 100)
        exp = {"credit_mid": round(cr, 4), "exit_cost": round(xo, 4), "pnl_mid_usd": pm,
               "pnl_after_cost_usd": round(pm - 7 * cr, 2), "pnl_at_exit_bar_close_usd": round((cr - xc) * 100),
               "max_loss_usd": round((w - cr) * 100, 2), "width_over_straddle": round(w / strad, 3),
               "entry_spot": st["entry_close"], "exit_spot": st["exit_bar_open"],
               "realized_move": round(st["exit_bar_open"] / st["entry_close"] - 1, 5),
               "implied_move": round(strad / st["entry_close"], 5)}
        exp["realized_over_implied"] = round(abs(st["exit_bar_open"] / st["entry_close"] - 1) / (strad / st["entry_close"]), 3)
        for f, v in exp.items():
            if abs(r[f] - v) > 0.011:
                bad.append(f"{r['trade_id']} {f}: file {r[f]} vs {v}")
        if not r["complete"]: bad.append(f"{r['trade_id']} marked incomplete")
        # nearest-strike sanity for 1x/2x wings
        if r["trade_id"].endswith(("-1x", "-2x")):
            m = 1 if r["trade_id"].endswith("-1x") else 2
            for strike, tgt in ((pw, b - m * strad), (cw, b + m * strad)):
                if abs(strike - tgt) > 2.5: bad.append(f"{r['trade_id']} wing {strike} far from {tgt:.2f}")
print(f"rows checked: {n}; problems: {len(bad)}")
for x in bad: print(" ", x)

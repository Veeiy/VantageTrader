#!/usr/bin/env python3
"""Build scores.json from stock_bars.json and legs_raw.json (both written from Robinhood
get_equity_historicals / get_option_historicals 30-minute bars in this folder)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
stock = json.load(open(os.path.join(HERE, "stock_bars.json")))
raw = json.load(open(os.path.join(HERE, "legs_raw.json")))

# Entry-price overrides (stray / stale prints). key -> (price used, bar label, note)
ENTRY_OVERRIDE = {
    "MDB 242.5P": (0.78, "2026-12-01T19:30:00Z",
                   "20:30Z bar open 0.01 / close 0.01 (high 0.93); 20:00Z close also 0.01, while 18:00Z-19:30Z "
                   "printed 0.70-0.84. Both 20:30Z open and close look like stray 0.01 prints, so the last "
                   "plausible print is used: 19:30Z bar close 0.78. With 0.01 instead the 2x credit would be 0.77 higher."),
    "CRDO 82P": (0.18, "2026-12-01T20:30:00Z",
                 "20:30Z bar open 0.01, close 0.18 (high 0.45); every earlier 12/01 bar from 18:00Z is 0.01 flat. "
                 "Close 0.18 used: 0.01 is implausible for an 82P while the 99P traded 1.38-1.98 and stock fell to "
                 "115.78 in that bar. With the open 0.01 instead the 2x credit would be 0.17 higher."),
}
EXIT_NOTES = {
    "MDB 337.5P": "exit open 54.25 is slightly below intrinsic (stock bar open 283.045 -> 54.455): non-simultaneous last-trade prints.",
    "GTLB 52C": "exit bar open 2.53, close 1.03 (stock 52.99 -> 50.175); both consistent with the stock move.",
    "OKTA 237.5C": "exit bar open 0.01 (high 0.61, close 0.21) looks stale; 0.01 kept per method. Using 0.21 would make OKTA-1x pnl_mid +20 (808 -> 828).",
    "CRDO 82P": "exit open/close 0.01; this contract printed 0.01 flat most of the time (stale-looking).",
}

def leg(sym, strike, cp):
    key = f"{sym} {strike:g}{cp}"
    r = raw[key]
    if key in ENTRY_OVERRIDE:
        e, bar, note = ENTRY_OVERRIDE[key]
    else:
        e, bar, note = r["e2030"][1], "2026-12-01T20:30:00Z", ""
    if key in EXIT_NOTES:
        note = (note + " " + EXIT_NOTES[key]).strip()
    return key, {"id": r["id"], "entry": e, "entry_bar": bar,
                 "bar_2030Z_open_close": r["e2030"],
                 "exit_open": r["x1500"][0], "exit_close": r["x1500"][1], "note": note}

# name -> (body_at_close, rows: [(suffix, put_wing, body, call_wing, row_note)])
PLAN = {
    "MDB": (337.5, [("1x", 290, 337.5, 385, ""),
                    ("2x", 242.5, 337.5, 430, "Put wing 242.5P entry uses 19:30Z close 0.78 (stray 0.01 prints at 20:00Z/20:30Z); see leg note.")]),
    "OKTA": (207.5, [("1x", 177.5, 207.5, 237.5, ""),
                     ("2x", 150, 207.5, 265, "Target put strike 149.5 is exactly between listed 149 and 150 (tie); 150 chosen (keeps both sides 57.5 wide).")]),
    "MRVL": (155, [("1x", 140, 155, 170, ""), ("2x", 126, 155, 185, "")]),
    "CRDO": (117, [("sweep", 105, 121, 137, "Sweep fly from the 11:48 PT sweep; priced on 20:30Z prints, not the sweep-time quotes."),
                   ("1x", 99, 117, 135, ""),
                   ("2x", 82, 117, 152.5, "82P entry uses the 20:30Z close 0.18, not the open 0.01; see leg note.")]),
    "GTLB": (47.5, [("sweep", 40, 46, 52, "Sweep fly; priced on 20:30Z prints."),
                    ("1x", 41, 47.5, 54, ""), ("2x", 35, 47.5, 60, "")]),
    "M": (25, [("sweep", 22, 25, 28, "Sweep fly; priced on 20:30Z prints. M reported 12/02 before the open."),
               ("1x", 22.5, 25, 27.5, "At-close body is 25 again (stock 24.80), same body as the sweep fly."),
               ("2x", 20.5, 25, 29.5, "")]),
}
WING_TARGETS = {}

out = {"method": (
    "Read-only paper scoring from Robinhood market data only (get_equity_historicals and get_option_historicals, "
    "30-minute regular-session bars; instruments from get_option_instruments, expiry 2026-12-04, all active). "
    "Entry = close of each leg's bar beginning 2026-12-01T20:30Z; exit = open of its bar beginning 2026-12-02T15:00Z "
    "(07:00 PT), with that bar's close also scored. Stock entry_spot = close of the 20:30Z 30-min bar, exit_spot = open "
    "of the 15:00Z bar. Body for 1x/2x rows = listed strike nearest the 20:30Z stock close; straddle = body call + body "
    "put entry prints; 1x/2x wings = listed strikes nearest body -/+ 1x and 2x straddle; sweep rows use the sweep strikes. "
    "Per 1 contract: credit = body C + body P - wings; exit_cost same on exit opens; pnl_mid = round((credit-exit_cost)*100); "
    "pnl_after_cost = pnl_mid - 7% of entry credit*100; max_loss = (wider side width - credit)*100; implied_move = "
    "at-close straddle / entry_spot (also used for sweep rows' width_over_straddle). Prices are last-trade prints, not mids, "
    "and the four legs are not simultaneous; the 12/02 14:30Z bars are mostly single flat prints and are not used."),
    "names": {}, "problems": []}

for sym, (body_close, rows) in PLAN.items():
    s = stock[sym]
    entry_spot, exit_spot = s["entry_close_2030Z"], s["exit_1500Z_open"]
    legs = {}
    def L(k, c):
        key, v = leg(sym, k, c)
        legs[f"{k:g}{c}"] = v
        return v
    bc, bp = L(body_close, "C"), L(body_close, "P")
    straddle = round(bc["entry"] + bp["entry"], 4)
    name = {"stock": {"entry_close": entry_spot, "exit_bar_open": exit_spot,
                      "exit_bar_close": s["exit_1500Z_close"], "open_1430Z": s["open_1430Z"]},
            "body_at_close": body_close, "straddle_entry": straddle,
            "wing_targets": {"1x": [round(body_close - straddle, 4), round(body_close + straddle, 4)],
                             "2x": [round(body_close - 2 * straddle, 4), round(body_close + 2 * straddle, 4)]},
            "legs": legs, "rows": []}
    for suf, pw, b, cw, rnote in rows:
        C, P, PW, CW = L(b, "C"), L(b, "P"), L(pw, "P"), L(cw, "C")
        credit = round(C["entry"] + P["entry"] - PW["entry"] - CW["entry"], 4)
        exit_cost = round(C["exit_open"] + P["exit_open"] - PW["exit_open"] - CW["exit_open"], 4)
        exit_cost_close = round(C["exit_close"] + P["exit_close"] - PW["exit_close"] - CW["exit_close"], 4)
        width = max(b - pw, cw - b)
        pnl_mid = round((credit - exit_cost) * 100)
        realized = exit_spot / entry_spot - 1
        implied = straddle / entry_spot
        name["rows"].append({
            "trade_id": f"{sym}-20261201-U1-{suf}", "strikes": [pw, b, cw],
            "width_over_straddle": round(width / straddle, 3),
            "credit_mid": credit, "exit_cost": exit_cost, "exit_cost_at_bar_close": exit_cost_close,
            "pnl_mid_usd": pnl_mid,
            "pnl_after_cost_usd": round(pnl_mid - 0.07 * credit * 100, 2),
            "pnl_at_exit_bar_close_usd": round((credit - exit_cost_close) * 100),
            "max_loss_usd": round((width - credit) * 100, 2),
            "entry_spot": entry_spot, "exit_spot": exit_spot,
            "realized_move": round(realized, 5), "implied_move": round(implied, 5),
            "realized_over_implied": round(abs(realized) / implied, 3),
            "complete": True, "note": rnote})
    out["names"][sym] = name

out["problems"] = [
    "MDB 242.5P (2x put wing): 12/01 20:30Z bar open and close both 0.01 (20:00Z close also 0.01) vs 0.70-0.84 earlier; entry uses 19:30Z close 0.78. With 0.01 instead: credit 45.77, pnl_mid -863. Treat MDB-2x as lower confidence.",
    "OKTA 237.5C (1x call wing): 12/02 15:00Z bar open 0.01 looks stale (high 0.61, close 0.21); kept per method. With 0.21, OKTA-1x pnl_mid would be 828 instead of 808.",
    "CRDO 82P (2x put wing): flat 0.01 prints all afternoon, 20:30Z close 0.18 used instead of open 0.01; exit 0.01 also stale-looking.",
    "OKTA 2x put wing: target 149.5 tied between listed 149 and 150; 150 chosen.",
    "MDB at-close body is 337.5 (stock 336.64), not the morning 327.5; OKTA body 207.5, not 212.5; MRVL body 155, not 148. Morning ids were not used.",
    "MDB 337.5P exit open 54.25 is below intrinsic at the stock bar open (54.455): prints are not simultaneous.",
    "12/02 14:30Z option bars are single flat prints (open=high=low=close) for every leg; only the 15:00Z bar is used for exit.",
    "Many far wings exit at 0.01 (min print); fills there would be worse in practice.",
    "Sweep rows are re-priced on 20:30Z prints, not on the 11:48 PT sweep quotes, so their credits differ from the live sweep.",
]
json.dump(out, open(os.path.join(HERE, "scores.json"), "w"), indent=1)
print("written")

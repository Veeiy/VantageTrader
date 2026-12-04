# Weekly scorecard, 2026-11-30 to 2026-12-04 (five sessions)

## Result (after fees)
| Trade | Line | Edge | Move / implied | P/L |
|---|---|---|---|---|
| ANT: Brad's last 5 shares, sold by him Sunday evening 11/29 at 92.60 (it books on Monday's UTC date) | owner hand | | | +13.06 |
- Week +13.06, all of it the owner's own sale. The agent placed, reviewed and closed nothing on any line: earnings, pilot and non-earnings 0 trades.
- Since the start (`live-metrics`, the one source for this page): 19 closed -78.93, adjustments +187.62, total +108.69. Win rate 58% (11 of 19), edge bias 1.18, realized/implied 0.89.
- Cost against mid: unchanged, no option trade closed this week. 0.058 of the credit over 17 closed trades, 0.042 on 12 earnings flies, 0.038 on the last ten (the replay assumes 0.07; its breakeven is 0.053 since 11/28).
- Account 1,453.19 (11/27 scorecard) to 0.00 (12/04, 13:20 PT). None of it is a trading result: Brad moved 990.00 out on Friday 11/27 at 17:22 PT, the ANT sale brought in 463.00, and he moved the last 466.89 out on Tuesday 12/01 at 07:06 PT. Flat since Sunday evening.
- Largest one-day loss of the week (P033): none, 0% of the prior day's account value. No day closed with a loss.
- Why the agent opened nothing: Monday the breaker hold, with a name cap of 140.07 (30% of 466.89) that RBRK's floor fly (509) did not fit; from Tuesday 07:06 PT an empty account, under the engine's own floor of 400. Short form (P112) at every check-in from Wednesday: 34 balance reads on the three days (11, 11 and 12), every one 0 and flat, no hand order.

## Names we skipped, scored
One basis for every row: 1 contract, option last-trade prints at the first exit bar (07:00 PT), then the same result after a cost of 7% of the credit. The fly is the gate's own sweep fly where the gate priced one, and the 1x fly where the edge gate stopped the name before any fly was priced; the Fly column says which. Recomputed from the paper rows in `state/earnings/live_metrics.jsonl` (first row of each name).

| Name (reported) | Fly | Blocked by | At the prints | After 7% cost | Max loss | Did the rule help? |
|---|---|---|---|---|---|---|
| RBRK (Mon pm) | 102/117/132, sweep | size (floor risk 509 against a 140 cap) and the hold | -25 | -104 | 366 | yes |
| CRDO (Tue pm) | 105/121/137, sweep, near-miss tier 0.92 | size (517 against the cap) | +53 | -31 | 405 | no difference |
| GTLB (Tue pm) | 40/46/52, sweep | size, and an at-the-money spread of 15 to 18% | -84 | -116 | 150 | yes |
| M (Wed am) | 22/25/28, sweep | the empty account from 07:06 PT; the hold alone at that morning's balance | -61 | -75 | 103 | yes |
| MDB (Tue pm) | 290/337.5/385, 1x | edge 1.45 | -879 | -1,115 | 1,380 | yes |
| OKTA (Tue pm) | 177.5/207.5/237.5, 1x | edge 1.27 | +808 | +661 | 903 | no: a winner missed |
| MRVL (Tue pm) | 140/155/170, 1x | edge 1.23 | +127 | +54 | 463 | no: a winner missed |
- Size and balance (4 names, worst GTLB -116): -117 at the prints, -325 after cost. Edge gate (3 names, worst MDB -1,115): +56 at the prints, -399 after cost. Seven names: -61 at the prints, -725 after cost.
- Read it small. The edge gate's sum is one loser against two winners, at 1x sizes of 463 to 1,380 a contract that this account could not have carried. Three events say nothing about the 1.10 line.
- Nothing was priced on Wed, Thu or Fri (short form), so the 24 names in those three windows (13, 11 and 0) went unscored, with the timing-unknown rows.
- Same-day paper desk (ran Mon and Tue only): 14 flies, +37.50 at the mid, -213 crossing. Mon 10 flies +370.50 / +143; Tue 4 flies -333.00 / -356. Whole record: 92 flies on 13 days, -983.50 at the mid, -3,154 crossing.
- Pilot: no probe. Mon the hold was the only block (IWM 271/273/275 priced flat to +16 at the 10:57 PT exit, before the cost of crossing). Tue the fly not taken (IWM 273/274/275, credit 0.75) printed 0.96 to close: -21 of a possible 25. Still 3 live probes, -28.

## Rules: helped or hurt this week
- Breaker hold (since 11/24): on Monday it was the only block on the pilot's IWM fly, which priced flat to +16 before crossing. On no earnings name was it the only block at the real balance. Neither helped nor hurt in dollars.
- 30% per-name ceiling (P103, P107): bound for the first time, at 140.07 on Monday and on Tuesday morning. RBRK (509 at the floor), CRDO (517) and GTLB (195) were over it. RBRK and CRDO sat in the near-miss tier and were over its half cap as well, so GTLB (-116) is the one name the ceiling alone decided on size. Helped, 1 name; the three together -251 after cost.
- Edge cutoff 1.10: -399 kept out on three names, two of them winners. One event carries it.
- Engine floor of 400: from Tuesday it stopped everything, as written. Nothing to compare.
- Balance at every check-in (P111, new Tuesday): read at 11 check-ins a day on Wed, Thu and Fri (34 reads; today's reflection read twice); the one or two replies a day that only said "covered" leaned on reads 2 to 10 minutes old, inside the 15-minute limit. No transfer since. It exists because Tuesday's 07:27 and 09:47 gates ran on 466.89 while the account held 0, found 4 h 41 min late.
- Short form (P112, new Wednesday): its measure failed on day one (an empty day cost about $50, the bar was $15) and it stays, because the cost is not in what the form skips. See usage below.
- No would-have number before the legs are priced (P111): kept. Tuesday's "full loss of about $509" on RBRK was wrong by a factor of four to twenty (-25 to -116 priced); nothing unpriced went to Brad after it.
- Not run this week: the Friday spread scan and the multi-leg attempt (short form; no entry to ride on).
- Grades this week: A 15, A- 2, B+ 3, B 1, C+ 1, C 5, D 2 (29 decisions). Both D's are Tuesday (an unpriced loss figure sent to Brad; gates run on a stale balance). The C's: a breaker latch written and taken back, two timestamps written ahead of the clock, and the lease commit without a selfcheck on two days.

## Lessons ledger
- Held: L010 selfcheck (+15 / -1, 3 neutral; 12 of 12 commits checked today, the lease commit included), L014 do it now (+13), L017 executable plans (+9), L011 (+6), L015 (+7, 2 neutral), L020 (+4), L026 cost (+8 / -2), L027 owner ticket (+5), L028 timers (+7 / -1).
- Hypotheses: H009 long straddle +16 / -15 (MDB against, OKTA for); H008 tight-end edge +14 / -9; H001 intraday gate +13 / -9; H004 wide-spread test +6 / -1; H011 same-day no edge +5 / -4; H010 expiry on exit day +4 / -0; H014 drift +3 / -2; H015 exit-priced +3 / -0 (parked 11/28); H016 VIX filter +1 / -1 (test Saturday); H003 clusters +1 / -2; H007 +0 / -1. None ready to propose, none weak.
- Proposals this week: 10 logged (P104 to P113). Implemented: P105, P106, P107, P108, P110, P111, P112, P113. Deferred: P104. Hard limit, with Brad: P109.
- Verified since the last scorecard: 23 events. Worked 9 (P013, P014, P023, P025, P028, P029, P033, P089, P090); inconclusive 12 (P008, P010, P015, P016, P018, P019, P020, P021, P022, P027, P034, P035); did not work 2 (P017, P112).
- Implemented with no verified event: 43 (it was 57; P102 takes 20 a Saturday). The count the ledger prints: `proposals`, implemented_not_verified.
- Scan coverage at the last Saturday replay (P016): 21 of the 23 priced names were on a watchlist that week; CRWD (edge 0.86) and ZS (1.74), both listed for Monday before the open, were not. Neither is under 0.85.
- Decided under the delegation since the last scorecard, with the words that reverse each: P107 the 30% ceiling in the pilot's gate too ("no ceiling"); P104 a half-size restart after a reset is deferred ("half size restart"); P105 the cost shrink line follows the replay's breakeven, not a fixed 9% ("cost line 9"); P112 the short form on an empty account ("full cycle" runs everything again, "paper only" keeps scoring, "watch on" keeps the account watch, "pause" stops the tasks). P106, P108, P110, P111 and P113 are data, tooling and process: no rule or size moved with them.
- Open with Brad (hard limits, no deadline on any of them): P109 whether the halt stays until "reset breaker" ("yes P109" or "no P109"); P092 the breaker counts option structures only; P053 data feed; P050 tastytrade. And the standing question since Tuesday: what the system does with an empty account.

## Usage (list prices, a comparison unit and not a bill; each day before its reflection run)
| Day | Total | Head | Agents | Rewrites inside a wake |
|---|---|---|---|---|
| Mon 11/30 | $49 | $34 | $15 in 6 | not counted yet |
| Tue 12/01 | $42 | $28 | $14 in 6 | not counted yet |
| Wed 12/02 | $50 | $50 | $0 | 6, $38 |
| Thu 12/03 | $25 | $25 | $0 | 1, $2 |
| Fri 12/04 | $35 | $35 | $0 | 7, $24 |
- Week about $201 for a week in which the agent could not trade. The three short-form days cost $110 with no agent running: about $37 a day, against about $45 a day on the six full-cycle days before them (11/23 to 12/01, the holiday left out).
- Where it goes: the head's own conversation being written to the cache again. Today's 7 rewrites split into 5 at wakes where the remote tool list was sent again (07:16, 08:16, 09:16, 09:45 and 10:16 PT, about $20) and 2 at context summarizations (06:48 and 09:47 PT, about $4). The five wakes with no re-send (06:36, 11:16, 11:46, 12:16, 13:12 PT) started warm at $0.11 to $0.20.
- The day's first call cost $4.20 at 294k tokens: inside the $4 to $5 written on Thursday.
- P113 day 2 of 5: rewrites passed $20 on 1 of 2 days ($2, then $24); agents at $5 or less on 2 of 2. No change before Saturday's go or no-go (PLAN.md section 9, item 9).

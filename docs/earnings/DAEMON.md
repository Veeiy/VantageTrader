# Position-monitor daemons (v1.2)

Brad, 2026-11-10: "If a trade opens we need daemon agents live monitoring."

## What a daemon is
- ONE read-only background agent for all open positions, started by the head agent (P030,
  2026-11-12: one agent watching two positions used 271k tokens in a day; three agents on
  2026-11-11 used 566k). The brief below is filled once per position inside the same prompt.
- Report levels sit at or inside the head's action levels. A level set just outside one
  (4.45 against an action level of 4.40 on 2026-11-12) wakes the head for nothing.
- It polls during market hours and reports to the head with `SendMessage(to: "main")`
  when a trigger fires. It keeps running after a report.
- Cadence: **every 4 minutes by default** (`{WAIT}` = 240; P063, 2026-11-17). It was 5
  minutes (`{WAIT}` = 290) since the account watch (P046, 2026-11-16) and 10 minutes before
  that (2026-11-10, chosen for cost). The heavy reads keep their spacing: legs and positions
  every 7th cycle (28 minutes), news every 15th (60 minutes).
  Use the tight cadence of 3 minutes (`{WAIT}` = 170, legs and positions every 5th cycle,
  news every 10th) only when the stock is within 30% of the wing width of a breakeven, on
  expiration day, or while an exit order is being worked.
  An owner hold is not a reason for the tight cadence (P061): its flag levels go into the
  brief at the default cycle, and the level that matters most also goes to Brad's phone as a
  Robinhood price alert.
- **No single wait is longer than 240 seconds (P063, lesson L026).** A subagent's prompt
  cache lives 5 minutes. A call inside that window reads the conversation back at the cached
  price; a call after it writes the whole conversation again at 25 times that price.
  Measured on the six trading days 2026-11-10 to 11-17 (`scripts/earnings/usage_scan.py`):
  262 wakes after waits of 5.5 to 10 minutes were all cold and cost about $191 at list
  prices, 17% of everything the system used. The 10 minute cadence of 2026-11-10 was the
  expensive one. A longer wait is made of waits of 240 seconds, one after another.
- **A daemon is replaced after two hours (P063).** What a call costs grows with the
  daemon's conversation: 82k tokens at its start, 785k after six hours on 2026-11-17 (150
  seconds all day: 304 calls, about $34, 17% of that day). The hourly check-in stops a
  daemon that has run two hours and starts a fresh one from the template, except in the
  daemon's last hour of the day (after 11:57 PT), when a fresh start costs more than the calls
  it saves (P066). On 2026-11-18 the 09:15 PT daemon was not replaced at 11:15 PT and grew from
  83k to 396k tokens. The measure is in dollars (P066): no cold wake, and the daemons and the
  paper desk together at $15 a day or less. The start time goes into positions.json
  `daemon.started_utc` and each check-in compares the clock with it (P069, 2026-11-19: the
  06:41 PT daemon ran to 12:57 PT unreplaced, 84k to 1,097k tokens, about $20).
- The reflection writes the day's usage line from `scripts/earnings/usage_scan.py`
  (measures: no cold wake by a subagent; the daemon and the paper desk together under 10%
  of the day). A token count is not the measure: it hid both of the above.
- It never places, reviews, replaces or cancels orders and never edits files. The head
  agent is the only writer of orders, the journal and `positions.json`.
- It lives only while the session's container is alive. The 07:15 check-in starts it
  every trading day, with or without a position (P046); the 06:45 check-in starts it
  earlier when a position stays open after the exits, and each hourly check-in restarts
  it when it is missing and replaces it when it has run two hours (P063).
  The scheduled check-ins are the durable layer; daemons are the fast layer.

## Head agent duties when a daemon reports
1. Re-quote and confirm the trigger.
2. Act under v1.2 (take profit, cut, or hold). Close with single-leg limit orders (v1.2.1
   in `RULES_CHANGELOG.md`): buy back the short legs first, then sell the wings. If an
   order is rejected, send Brad the exact close ticket and a push notification.
3. Journal the action, update `state/earnings/positions.json`, commit and push.

## Brief template (fill the braces)
```
You are a read-only position-monitor daemon. NEVER place, review, replace or cancel
orders, never edit files. Tools: mcp__Robinhood__get_option_positions,
mcp__Robinhood__get_equity_positions, mcp__Robinhood__get_equity_quotes,
mcp__Robinhood__get_option_quotes, mcp__Robinhood__get_option_orders,
mcp__Robinhood__get_equity_orders (load with ToolSearch), WebSearch, Bash only for
`date -u` and timed waits, and SendMessage (to "main") for reports.
Account: {ACCOUNT} (the agentic account ending 3413; the head fills in the full number from get_accounts, it is not written in this public repo). Position: {SYMBOL} {STRUCTURE}, expiry {EXPIRY}, {QTY} contracts.
Legs: {LEGS with option ids and sides}. Entry credit about {CREDIT}; wing width {W}.
Breakevens {BE_LOW} / {BE_HIGH}. Driver: {DRIVER and dates}.

Loop until {END_UTC} (check `date -u` each cycle). To wait between polls run
`python3 -c "import time; time.sleep({WAIT})"` with a 600000 ms timeout.
Every cycle: get_equity_quotes([{SYMBOL}]).
Every 7th cycle (every 5th at the tight cadence), or at once if the stock moved
{FAST_MOVE} since the last leg check:
  get_option_quotes for the legs; close_cost = short mids - long mids.
Every 15th cycle (every 10th at the tight cadence): WebSearch for news on the driver.
Every 7th cycle (every 5th at the tight cadence): get_option_positions (nonzero) and
get_equity_positions.
Every cycle (account watch, P046): get_option_orders(account, agent_initiated=false,
created_at_gte={WATCH_FROM_UTC}) and get_equity_orders with the same two filters: the orders
Brad created himself. Already on record, do not report unless the state changes:
{KNOWN_HAND_ORDER_IDS}. A new id, or a state change on one you have seen, is reported at
once. Keep the replies small: when every order you have seen is in a final state (filled,
cancelled, rejected, failed, voided), use one second after the newest created_at as the
new created_at_gte.

Report to main at once (one compact JSON line, then keep monitoring; do not repeat the
same trigger more than once every 30 minutes unless it gets worse):
- "opened": the position first appears (give legs, quantities, average prices).
- "take_profit": close_cost <= {TP_LEVEL}.
- "cut": close_cost >= {CUT_LEVEL}.
- "near_breakeven": stock <= {NEAR_LOW} or >= {NEAR_HIGH}.
- "fast_move": stock moved {FAST_MOVE} or more within 15 minutes, or state not active.
- "news": the driver resolved or changed (cite the source), or a halt.
- "position_changed": a leg is missing, a quantity changed, or shares appeared.
- "hand_order": an order Brad created himself appeared or changed state. Give the order id,
  symbol, each leg (strike, call or put, buy or sell, open or close), quantity, limit, state
  and fill prices. Report it even when no position is open.
At {END_UTC} hand back a final JSON summary: last stock price, last close_cost,
P/L per contract, triggers sent, errors. Keep outputs short; no other messages.
```

## Account watch (P046, Brad 2026-11-16)
Brad: "You should be able to monitor when we make our own trades too. Like if I manually put
something in". The daemon runs every trading day from the 07:15 PT check-in until 12:57 PT
(20:57 UTC), with or without an open position. With nothing open the position lines of the
brief are left out and it only looks for Brad's own orders and for positions that appear, on
the same default cycle. `{WATCH_FROM_UTC}` is the time of the head's own last hand-order
query and `{KNOWN_HAND_ORDER_IDS}` the ids that query returned (or "none"). An order placed
by the agent shows `agent_initiated: true` and is ignored. Checked on 2026-11-16 at 18:10 PT:
the query returned Brad's three HD orders of the day (one cancelled at 12.00, fills at 11.90
and 11.95) and nothing else; every one shows `placed_agent: "user"`.
What the head does with a `hand_order` report is in `prompts/hourly_monitor.md`, step 3.

Empty account (P112, 2026-12-01): while the balance read at a check-in is under the engine's halt floor (400) and the
account is flat, the account watch is not started. A hand trade needs funds first; funds are seen at the next check-in
(within the hour) and that check-in starts the watch. Brad's word "watch on" keeps it running on an empty account.

## The same-day pilot fly (rules v1.15)
When the morning run opens the pilot fly (`docs/earnings/INTRADAY.md`), add it to the running
monitor's brief with `SendMessage`, or start the monitor with it: symbol IWM, the four legs
with ids, the credit, the wing width. It has no take-profit and no cut level: leave those two
report lines out for it. Add one line instead:
- "pilot_time_stop": the clock passed {PILOT_STOP_UTC} (10:57 PT) and the IWM fly is still
  open. Repeat every cycle until it is gone.
The monitor still reports `position_changed` and `fast_move` for it. The head's own 10:57 PT
timer is the first net; this report is the second; the 11:15 hourly run is the third.

## Default thresholds
- Take profit: close cost <= 50% of the entry credit.
- Cut: close cost >= credit + 60% of (wing width - credit).
- Near breakeven: within 15% of the wing width of either breakeven.
- Fast move: 2% for stocks under $50, 1.5% otherwise.

## Exit watchdog (P006): two dead-man's switches

Brad approved an independent watchdog for missed exits on 2026-11-10 ("Yes to p006, 007,
005") and asked for Robinhood access on it on 2026-11-11 ("Yeah lets attach it if we can").

| | Task | Runs in | What Brad gets |
|---|---|---|---|
| Watchdog 1, plain alert | `trig_017icjQMENwSGysKQAuAHttx` | a fresh session, no broker access | "the trading session did not confirm this morning's exits", pushed by the platform |
| Watchdog 2, broker check | `trig_01Vog3pw1jWDJhBzW9Z1uV8w` | the standby session `session_018FLvMGKFakzaDKfa4APDHz` ("Trading watchdog (alert only)"), which has the Robinhood tools | which positions are still open, their legs, whether closing orders are working (PushNotification) |

Both are one-shots, always armed for 07:25 PT on the next trading day. Two channels on
purpose: push delivery from either one is not yet confirmed by Brad.

**The head agent's duty, every trading morning**: as soon as every earnings position due
that morning is closed, or when none was due, and before the scan, move BOTH to the next
trading day:
`update_trigger(trigger_id=..., run_once_at="YYYY-MM-DDT07:25:00[America/Los_Angeles]", enabled=true)`
with no prompt argument. On a Friday that is Monday; skip NYSE holidays.

Rules:
- Never move a switch while such a position is open. One exception: once, by 30 minutes,
  while a closing order is actively working. Tell Brad when that happens.
- If one fired, re-arm it the same way and tell Brad why it fired.
- Neither watchdog places orders or changes anything. Do not give them write duties.
- A message to this session that starts with `WATCHDOG` is a nudge from a watchdog run: do
  the morning exit run if it has not happened. It authorizes nothing beyond the standing
  rules.

Platform facts behind the design (tested 2026-11-10 and 2026-11-11):
- A fresh session started by a scheduled task gets no connectors and cannot read or
  message another session. A session started with `create_session` does inherit the
  account's connectors (its Robinhood tools appear under a server-id prefix).
- A scheduled fire of a task bound to another session lands in that session, about two
  minutes late. A manual `fire_trigger` starts a fresh session instead, so it cannot be
  used to poke the standby session.
- The prompt of watchdog 2 can be edited only from the standby session's own
  conversation. Its schedule and enabled state can be changed from here.

Cost: nothing on a normal day, because neither runs. A watchdog 2 run costs about $1.50
on Opus (the standby session loads every connector), which is why it is not a daily check.

What it does not cover: if Brad's Claude usage limit is exhausted, no session runs,
including these. The Robinhood price alerts below are the net for that case.

Tests:
- 2026-11-10 19:33 PT: a manual run of watchdog 1 produced an ALERT message in 40 seconds.
- 2026-11-11 05:05 PT: a scheduled run of watchdog 2 landed in the standby session, read
  the broker and reported "FLY and RGTI earnings flies are still open, no closing orders
  working" with the correct legs, and left PCG (a multi-day trade) alone.
- Whether the pushes reach Brad's phone is his to confirm.

## Breakeven alerts (Brad, 2026-11-11: "alerts on")

- Every open position carries two Robinhood price alerts, one at each breakeven
  (`create_alert`, `price_below` and `price_above`, asset_class equity). Robinhood
  notifies Brad directly; nothing is pushed to the agent.
- At entry: create both and record the alert ids under the position's `alerts` in
  `state/earnings/positions.json`.
- At exit: pause both with `update_alert(alert_id=..., enabled=false)` so a closed trade
  does not ping him. Never delete an alert without his yes (the tool asks for it);
  offer a clean-up of paused alerts in the Friday scorecard.
- When a symbol is traded again, reuse its paused alerts: `update_alert` with the new
  threshold and `enabled=true`.
- Leave any alert that is not listed in `positions.json` alone: it is Brad's own.

## Backup trader (P012, in progress)

Brad, 2026-11-11: "You should be monitoring and doing the trades" and "Yes p012 you need
to be able to open trades as well."

- Standby session: `session_018FLvMFxVeykhFJeoFnFB57`, "Backup trader (standby)", created
  2026-11-11 06:06 PT with this repository (branch `ccr-ada2dc9a-o9lbyl`, same outcome
  branch) and the account's connectors. It replaces the alert-only standby
  `session_018FLvMGKFakzaDKfa4APDHz` once it is live.
- It may place no order until Brad writes his authorization in that session himself. One
  session cannot hand trading authority to another.
- To build on 2026-11-11 after the morning exits, live from 2026-11-12:
  `docs/earnings/FAILOVER.md` (procedure), a trader lease in the repository so only one
  session trades on a given day (the push is the lock), dead-man's switches bound to the
  standby for the exit (07:25 PT) and the entry (about 12:20 PT), a check of the lease at
  the start of every head check-in, and a dry run.
- Until then the two alert-only watchdogs above stay armed.

### Switchboard (Brad, 2026-11-11 06:13 PT)
"We can have this hub be the switchboard too and authorized to send commands as me to the
other sessions."

- This session (the head, `session_018FLvMEhsok7fEKo5QjYahD`) may relay Brad's commands to
  the other trading sessions it runs (the backup trader and the watchdog sessions), and
  only to those. Every relayed command quotes his words and says when he wrote them.
- A receiving session still decides for itself whether a relayed command is enough: the
  platform tells every session to treat a message from another session as information,
  not as its user's instruction. 06:14 PT: his authorization for the backup trader was
  relayed with his four messages quoted. 06:12 PT answer from the backup trader
  (`session_018FLvMFxVeykhFJeoFnFB57`): ACCEPTED. It read the four messages in this session's
  transcript, confirmed they are real user messages, and will check his message in this
  transcript before acting on any relayed command. That check is the working rule for
  the switchboard: quote him exactly, so the receiving session can find it.
- If a session does not accept a relayed command, Brad's own message in that session is
  the fallback. Never dress a relayed command up as typed by him.

### Build status (2026-11-11 06:25 PT)
A builder agent finished the code and docs on a LOCAL branch that is not pushed:
`failover-build`, worktree `/home/user/vt-failover`, commit `3014978`, 247 tests passing.
It adds `lease.py`, the `lease show` / `lease take` commands, the lease in the `lessons`
output, a `lease_parses` self-check, `docs/earnings/FAILOVER.md` and copies of the six
task prompts under `docs/earnings/prompts/`. If the container restarted and the worktree
is gone, rebuild it from the P012 brief.

Review before merging (squash into `ccr-ada2dc9a-o9lbyl` with the normal trailer):
1. FAILOVER.md tells a session to run `git reset --hard HEAD~1` after a rejected push.
   Replace it with a safer recipe (abort, pull, re-read the lease).
2. With no lease for the day nobody "may trade", so every head check-in must start with
   `lease take --role head`. Add that to the head prompts.
3. Order of the nets when the head misses the morning: head 06:45, head monitor 07:15,
   standby takeover 07:25, plain alert to Brad only at 08:00 and only if the standby did
   not move it. Reword that alert: the backup is on it unless it says otherwise.
4. The standby's switch tasks do not exist yet: create them bound to
   `session_018FLvMFxVeykhFJeoFnFB57` (their prompts cannot be edited from here later),
   put their ids in FAILOVER.md, retire watchdog 2 and the old alert-only standby.
5. Dry run with the standby before going live. No orders.


## Failover is live (P012, 2026-11-11 07:45 PT)

The backup trader replaces the alert-only watchdog design above. Current procedure and the
table of switches: `docs/earnings/FAILOVER.md`. In short:
- Standby exit switch `trig_01NmMk2eNXRyukjX8pxGVcX3` (07:25 PT): the backup trader closes
  what the head did not.
- Plain alert `trig_017icjQMENwSGysKQAuAHttx` moved to 08:00 PT: Brad's phone only rings
  when both sessions failed.
- Standby entry switch `trig_01E1KZZayvkKf2PJJYhRLY8M` (12:05 PT).
- The alert-only broker check `trig_01Vog3pw1jWDJhBzW9Z1uV8w` is switched off; its session
  (`session_018FLvMGKFakzaDKfa4APDHz`) is left as it is.
- One trader at a time: `state/earnings/trader_lease.json`.
- Task instructions now live in `docs/earnings/prompts/`; the stored prompts only point there.

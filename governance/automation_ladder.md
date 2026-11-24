# How a pattern becomes an automation

1. A desk notices the founder approved the same kind of draft 5 times with no edits (threshold in founder/thresholds.yaml, default 5).
2. The Learning Council proposes: "From now on, do X without asking." One line, with the 5 examples.
3. The founder taps yes. The rule is written to memory/<department>/rules.md with the date and the examples.
4. Any change in a law, a number, a price or a counterparty sends the task back to approval mode automatically.
5. Every automation can be undone: `python3 governance/rollback.py restore <snapshot> --founder-yes` (only after the founder says yes).

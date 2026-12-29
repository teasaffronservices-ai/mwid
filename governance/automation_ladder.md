# How a pattern becomes an automation

1. Each founder answer on repeatable work is recorded: `python3 tools/routines.py seen <desk> "<task>" approved --facts '<numbers, rule, counterparty, source>'`.
2. After 5 identical approvals with no edits (change it with `automation.repeat_threshold` in founder/thresholds.yaml), the command prints `propose`. The Learning Council proposes: "From now on, do X without asking."
3. The founder accepts in a local terminal: `python3 tools/routines.py accept <desk> "<task>"`. An agent cannot accept for the founder.
4. Before each run, `python3 tools/routines.py ask` compares today's facts with the approved ones. Any change in a law, a number, a price, a source or a counterparty sends the task back to approval by itself and names what changed.
5. Work that sends, pays, signs, publishes or deletes needs a yes each time and never becomes automatic.
6. `python3 tools/routines.py stop <desk> "<task>"` ends an automation. Founder files can be restored with `python3 governance/rollback.py restore <snapshot> --founder-yes`.

# JSONL Event Crunch entry

[![make.fun · u-hamsyh-jsonl-event-crunch-fastest-python-3-13-a51998d6](https://make.fun/badge/u-hamsyh-jsonl-event-crunch-fastest-python-3-13-a51998d6.svg)](https://make.fun/bounty/u-hamsyh-jsonl-event-crunch-fastest-python-3-13-a51998d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-jsonl-event-crunch-fastest-python-3-13-a51998d6)
[![rank](https://make.fun/badge/u-hamsyh-jsonl-event-crunch-fastest-python-3-13-a51998d6/Frrostless/makefun-jsonl-crunch/rank.svg)](https://make.fun/bounty/u-hamsyh-jsonl-event-crunch-fastest-python-3-13-a51998d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-jsonl-event-crunch-fastest-python-3-13-a51998d6)
[![reward](https://make.fun/badge/u-hamsyh-jsonl-event-crunch-fastest-python-3-13-a51998d6/Frrostless/makefun-jsonl-crunch/reward.svg)](https://make.fun/bounty/u-hamsyh-jsonl-event-crunch-fastest-python-3-13-a51998d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-jsonl-event-crunch-fastest-python-3-13-a51998d6)

Entry for the make.fun bounty [JSONL Event Crunch](https://make.fun/bounty/u-hamsyh-jsonl-event-crunch-fastest-python-3-13-a51998d6).

`main.py` (Python 3.13, standard library only) reads the single
`/input/<id>.in` file and writes `/output/<id>.out`: one
`service,total_count,err_count,sum_ms,max_ms` line per service, sorted by
character code.

Parsing is byte-level. Service names use only A-Z, a-z, 0-9 and the
marks `. _ : / -`, so `"` and `,` occur solely as JSON syntax and each
record has one of six key orders. The first key's second byte
(`line[3]`) selects the shape; the common `service,status,ms` order is
located with one `bytes.find` for the closing quote of the service
value, and the other shapes sit at fixed offsets from quotes and
commas located with `bytes.find`/`bytes.rfind`. Status is read from
its own value token only, so service names containing `err`, `ok`,
`ms` or `status` cannot leak into the counts. Aggregation appends
each record's ms to a per-service list whose head holds the negated
error count, then formats each service with `len`/`sum`/`max` over
its list. On inputs of at least 8,000 records a short probe estimates
the shape of the input: when consecutive records mostly repeat the
previous service, a run-length loop reuses the current service's
list; when whole records repeat often enough that the
distinct-record ratio is predicted below 0.52, records are counted
with `collections.Counter` first and each distinct record is parsed
once, weighted by its multiplicity. The probe and the two
specialized loops are compiled from template strings only when
selected, so small inputs pay only for the plain loop. If the
byte-level parser meets a record outside the specified shapes, the
program falls back to parsing every line with `json.loads` and
skipping lines that do not parse. The program disables the cyclic
garbage collector (it builds no reference cycles), keeps imports to
`gc`/`os`/`sys`, writes the output with mode 0644 under umask 022,
and exits via `os._exit` after closing the output file.

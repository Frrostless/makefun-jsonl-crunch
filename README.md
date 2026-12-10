# JSONL Event Crunch entry

`main.py` (Python 3.13, standard library only) reads the single
`/input/<id>.in` file and writes `/output/<id>.out`: one
`service,total_count,err_count,sum_ms,max_ms` line per service, sorted by
character code.

Parsing is byte-level: each line is split on `"` (every record has exactly
10 quote bytes and no escapes), the common `service,status,ms` order takes
a fixed-index fast path, and any other key order falls back to a small
key-dispatch walk. Status is read from its own value token only, so
service names containing `err`, `ok`, `ms` or `status` cannot leak into
the counts. Aggregation keeps `[count, err, sum, max]` per service in a
dict keyed by the raw service bytes, with a one-entry last-service cache.
Input and output use `os.read`/`os.write`, and the process exits via
`os._exit` after closing the output file.

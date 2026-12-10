# JSONL Event Crunch entry

`main.py` (Python 3.13, standard library only) reads the single
`/input/<id>.in` file and writes `/output/<id>.out`: one
`service,total_count,err_count,sum_ms,max_ms` line per service, sorted by
character code.

Parsing is byte-level: service names use only A-Z, a-z, 0-9 and the marks
`. _ : / -`, so the bytes `" { }` occur solely as JSON syntax and are
deleted in one C `bytes.translate` pass. Each record then reads
`service:NAME,status:ok|err,ms:N` in some key order; lines are split on
`,` and the common `service,status,ms` order takes a fixed-offset fast
path (service from offset 8, the error flag from the status value's first
byte, ms via `int` on the digit slice), while any other key order falls
back to a small key-dispatch walk. Status is read from its own value
token only, so service names containing `err`, `ok`, `ms` or `status`
cannot leak into the counts. Aggregation keeps `[count, err, sum, max]`
per service in a dict keyed by the raw service bytes, with a one-entry
last-service cache. Input and output use `os.read`/`os.write` (output
mode 0644), and the process exits via `os._exit` after closing the
output file.

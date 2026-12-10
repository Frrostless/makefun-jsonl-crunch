# JSONL Event Crunch entry

`main.py` (Python 3.13, standard library only) reads the single
`/input/<id>.in` file and writes `/output/<id>.out`: one
`service,total_count,err_count,sum_ms,max_ms` line per service, sorted by
character code.

Parsing is byte-level with no JSON or regex machinery. Service names use
only A-Z, a-z, 0-9 and the marks `. _ : / -`, so `"` occurs solely as
JSON syntax and each record has one of six key orders. The first key's
second byte (`line[3]`) selects the shape; every field then sits at a
fixed offset from a quote located with `bytes.find` (the common
`service,status,ms` order needs one find, two slices and one `int`).
Status is read from its own value token only, so service names
containing `err`, `ok`, `ms` or `status` cannot leak into the counts.
Aggregation keeps run-length locals for the current service and merges
them into a `[count, err, sum, max]` dict entry on service change, which
is cheap both when records cluster by service and when they do not.
Input and output use `os.read`/`os.write` (output mode 0644), imports
are limited to `os`/`sys`, and the process exits via `os._exit` after
closing the output file.

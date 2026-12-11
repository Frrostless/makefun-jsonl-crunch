# JSONL Event Crunch entry

`main.py` (Python 3.13, standard library only) reads the single
`/input/<id>.in` file and writes `/output/<id>.out`: one
`service,total_count,err_count,sum_ms,max_ms` line per service, sorted by
character code.

Parsing is byte-level. Service names use only A-Z, a-z, 0-9 and the
marks `. _ : / -`, so `"` and `,` occur solely as JSON syntax and each
record has one of six key orders. The first key's second byte
(`line[3]`) selects the shape; the common `service,status,ms` order is
located with one `bytes.find` of the `","status":"` separator, and the
other shapes sit at fixed offsets from quotes located with
`bytes.find`/`bytes.rfind`. Status is read from its own value token
only, so service names containing `err`, `ok`, `ms` or `status` cannot
leak into the counts. Aggregation appends each record's ms to a
per-service list and counts errors alongside, then formats each
service with `len`/`sum`/`max` over its list. On inputs of at least
50,000 records where one service dominates a 600-record sample, that
service's canonical records are aggregated in bulk over the raw bytes
(one regex `findall` for its ms values plus a byte count of its error
records) and filtered out of the per-line loop; its remaining records
still go through the loop and merge at formatting time. The program
disables the cyclic garbage collector (it builds no reference cycles),
keeps imports to `gc`/`os`/`sys` plus a lazy `re` on the bulk path,
writes the output with mode 0644 under umask 022, and exits via
`os._exit` after closing the output file.

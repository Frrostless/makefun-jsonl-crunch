import gc
import os
import sys

_PARSE = """        b3 = line[3]
        if b3 == 101:
            e = _find(line, b'"', 12)
            s = line[12:e]
            if line[e + 3] == 115:
                er = line[e + 12] == 101
                ms = _int(line[e + 21 + er:-1])
            else:
                ms = _int(line[e + 7:_find(line, b",", e + 7)])
                er = line[-5] == 101
        elif b3 == 116:
            se = _find(line, b'"', 12)
            er = line[11] == 101
            if line[se + 3] == 115:
                e = _find(line, b'"', se + 13)
                s = line[se + 13:e]
                ms = _int(line[e + 7:-1])
            else:
                ms = _int(line[se + 7:_find(line, b",", se + 7)])
                s = line[_rfind(line, b'"', 0, -2) + 1:-2]
        else:
            c = _find(line, b",", 6)
            ms = _int(line[6:c])
            if line[c + 3] == 101:
                e = _find(line, b'"', c + 12)
                s = line[c + 12:e]
                er = line[-5] == 101
            else:
                er = line[c + 11] == 101
                s = line[_rfind(line, b'"', 0, -2) + 1:-2]
"""

_AGG_RUN = """        if s == ls:
            lap(ms)
            if er:
                lg[0] -= 1
        else:
            try:
                g = d[s]
            except KeyError:
                g = [-er, ms]
                d[s] = g
            else:
                g.append(ms)
                if er:
                    g[0] -= 1
            ls = s
            lg = g
            lap = g.append
"""

_AGG_DEDUP = """        g = get(s)
        if g is None:
            d[s] = [k, er * k, ms * k, ms]
        else:
            g[0] += k
            if er:
                g[1] += k
            g[2] += ms * k
            if ms > g[3]:
                g[3] = ms
"""

_PROBE_SRC = """def _probe(lines, _find=bytes.find):
    n = len(lines)
    if n >= 30000:
        runs = tot = 0
        for start in (0, n // 2):
            prev = None
            for line in lines[start:start + 300]:
                if len(line) < 20:
                    continue
                tot += 1
                a = _find(line, b'"service":"')
                s = line[a + 11:_find(line, b'"', a + 11)]
                if s == prev:
                    runs += 1
                prev = s
        if tot and runs * 10 >= tot * 7:
            return 1
    m = 1200 if n >= 30000 else 600
    lc = {}
    for line in lines[:m]:
        lc[line] = lc.get(line, 0) + 1
    lp = 0
    for k in lc.values():
        lp += k * (k - 1)
    if lp:
        x = n * lp / (m * (m - 1))
        if (1 - 2.718281828459045 ** (-x)) / x < 0.52:
            return 3
    return 0
"""

_FALLBACK_SRC = """def _fallback(lines):
    import json
    d = {}
    for line in lines:
        if not line:
            continue
        try:
            r = json.loads(line)
            s = r["service"].encode()
            ms = int(r["ms"])
            er = r["status"] == "err"
        except Exception:
            continue
        g = d.get(s)
        if g is None:
            d[s] = [-er, ms]
        else:
            g.append(ms)
            if er:
                g[0] -= 1
    return d
"""


def _exec_loop(mode, lines, d):
    if mode == 3:
        from collections import Counter

        hdr = "    for line, k in cnt.items():\n"
        agg = _AGG_DEDUP
        ns = {"cnt": Counter(lines)}
    else:
        hdr = "    for line in lines:\n"
        agg = _AGG_RUN
        ns = {}
    src = (
        "def _run(lines, d, _int=int, _find=bytes.find, _rfind=bytes.rfind):\n"
        "    ls = None\n    lg = None\n    lap = None\n"
        "    get = d.get\n"
        + hdr + _PARSE + agg
    )
    exec(src, ns)
    ns["_run"](lines, d)


def main():
    gc.disable()
    os.umask(0o022)
    argv = sys.argv
    if len(argv) > 1:
        inp = argv[1]
        outp = argv[2] if len(argv) > 2 else inp[:-3] + ".out" if inp.endswith(".in") else inp + ".out"
    else:
        name = [f for f in os.listdir("/input") if f.endswith(".in")][0]
        inp = "/input/" + name
        outp = "/output/" + name[:-3] + ".out"
        os.makedirs("/output", exist_ok=True)
    data = open(inp, "rb").read()
    _int = int
    _find = bytes.find
    _rfind = bytes.rfind
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    mode = 0
    if len(lines) >= 8000:
        ns = {}
        exec(_PROBE_SRC, ns)
        mode = ns["_probe"](lines)
    d = {}
    try:
        if mode == 0:
            for line in lines:
                b3 = line[3]
                if b3 == 101:
                    e = _find(line, b'"', 12)
                    s = line[12:e]
                    if line[e + 3] == 115:
                        er = line[e + 12] == 101
                        ms = _int(line[e + 21 + er:-1])
                    else:
                        ms = _int(line[e + 7:_find(line, b",", e + 7)])
                        er = line[-5] == 101
                elif b3 == 116:
                    se = _find(line, b'"', 12)
                    er = line[11] == 101
                    if line[se + 3] == 115:
                        e = _find(line, b'"', se + 13)
                        s = line[se + 13:e]
                        ms = _int(line[e + 7:-1])
                    else:
                        ms = _int(line[se + 7:_find(line, b",", se + 7)])
                        s = line[_rfind(line, b'"', 0, -2) + 1:-2]
                else:
                    c = _find(line, b",", 6)
                    ms = _int(line[6:c])
                    if line[c + 3] == 101:
                        e = _find(line, b'"', c + 12)
                        s = line[c + 12:e]
                        er = line[-5] == 101
                    else:
                        er = line[c + 11] == 101
                        s = line[_rfind(line, b'"', 0, -2) + 1:-2]
                try:
                    g = d[s]
                except KeyError:
                    d[s] = [-er, ms]
                else:
                    g.append(ms)
                    if er:
                        g[0] -= 1
        else:
            _exec_loop(mode, lines, d)
    except (IndexError, ValueError):
        ns = {}
        exec(_FALLBACK_SRC, ns)
        d = ns["_fallback"](lines)
        mode = 0
    parts = []
    ap = parts.append
    if mode == 3:
        for s in sorted(d):
            g = d[s]
            ap(b"%s,%d,%d,%d,%d" % (s, g[0], g[1], g[2], g[3]))
    else:
        for s in sorted(d):
            v = d[s]
            if len(v) == 2:
                ms = v[1]
                ap(b"%s,1,%d,%d,%d" % (s, -v[0], ms, ms))
            else:
                ap(b"%s,%d,%d,%d,%d" % (s, len(v) - 1, -v[0], sum(v) - v[0], max(v)))
    out = b"\n".join(parts)
    if out:
        out += b"\n"
    f = open(outp, "wb")
    f.write(out)
    f.close()
    os._exit(0)


main()

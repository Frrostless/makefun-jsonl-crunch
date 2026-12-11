import gc
import os
import sys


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

    # Byte-level parse: line[3] selects the key-order shape; the
    # service-first/status-second shape is located with one find of
    # the '","status":"' separator, other shapes use fixed offsets
    # from quotes found with bytes.find. Records append their ms
    # to a per-service list; error counts accumulate alongside. On
    # large inputs a dominant service's canonical records are
    # aggregated in bulk over the raw bytes and filtered out.
    lines = data.split(b"\n")
    if lines[-1] == b"":
        lines.pop()
    _int = int
    _find = bytes.find
    _rfind = bytes.rfind
    SEP = b'","status":"'

    dom_s = None
    dcnt = derr = dtot = dmax = 0
    if len(lines) >= 50000:
        scount = {}
        for line in lines[:600]:
            if line[3] == 101:
                s = line[12:_find(line, b'"', 12)]
            else:
                a = _find(line, b'"service":"') + 11
                s = line[a:_find(line, b'"', a)]
            scount[s] = scount.get(s, 0) + 1
        dom_s = max(scount, key=scount.get)
        if scount[dom_s] * 20 >= 600 * 7:
            prefix = b'{"service":"' + dom_s + b'","status":"'
            import re
            pat = re.compile(rb'\{"service":"' + re.escape(dom_s) + rb'","status":"(?:err|ok)","ms":(\d+)\}')
            ints = list(map(_int, pat.findall(data)))
            dcnt = len(ints)
            derr = data.count(prefix + b"err")
            dtot = sum(ints)
            dmax = max(ints) if dcnt else 0
            lines = [ln for ln in lines if not ln.startswith(prefix)]
        else:
            dom_s = None

    d = {}
    ec = {}
    get = d.get
    ecget = ec.get
    for line in lines:
        b3 = line[3]
        if b3 == 101:
            e = _find(line, SEP, 12)
            if e > 0:
                s = line[12:e]
                er = line[e + 12] == 101
                ms = _int(line[e + 21 + er:-1])
            else:
                e = _find(line, b'"', 12)
                s = line[12:e]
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
        g = get(s)
        if g is None:
            d[s] = [ms]
        else:
            g.append(ms)
        if er:
            ec[s] = ecget(s, 0) + 1

    if dom_s is not None and dom_s not in d:
        d[dom_s] = []
    parts = []
    ap = parts.append
    for s in sorted(d):
        v = d[s]
        if s == dom_s:
            mx = max(v) if v else 0
            if dmax > mx:
                mx = dmax
            ap(b"%s,%d,%d,%d,%d" % (s, len(v) + dcnt, ecget(s, 0) + derr, sum(v) + dtot, mx))
        elif len(v) == 1:
            ms = v[0]
            ap(b"%s,1,%d,%d,%d" % (s, ecget(s, 0), ms, ms))
        else:
            ap(b"%s,%d,%d,%d,%d" % (s, len(v), ecget(s, 0), sum(v), max(v)))
    out = b"\n".join(parts)
    if out:
        out += b"\n"
    f = open(outp, "wb")
    f.write(out)
    f.close()
    os._exit(0)


main()

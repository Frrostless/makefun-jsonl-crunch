import os
import sys


def main():
    os.umask(0o022)
    argv = sys.argv
    if len(argv) > 1:
        inp = argv[1]
        outp = argv[2] if len(argv) > 2 else inp[:-3] + ".out" if inp.endswith(".in") else inp + ".out"
    else:
        names = os.listdir("/input")
        name = names[0]
        for f in names:
            if f.endswith(".in"):
                name = f
                break
        inp = "/input/" + name
        stem = name[:-3] if name.endswith(".in") else name
        outp = "/output/" + stem + ".out"
        os.makedirs("/output", exist_ok=True)

    fd = os.open(inp, os.O_RDONLY)
    size = os.fstat(fd).st_size
    chunks = []
    got = 0
    while got < size:
        chunk = os.read(fd, size - got)
        if not chunk:
            break
        chunks.append(chunk)
        got += len(chunk)
    os.close(fd)
    data = chunks[0] if len(chunks) == 1 else b"".join(chunks)

    # Byte-level parse (see v3 notes): line[3] selects the key-order shape,
    # fields sit at fixed offsets from quotes located with bytes.find.
    # A 600-line sample decides the aggregation mode (run-length locals
    # vs direct dict updates) and whether one service dominates the
    # service-first/status-second shape; a dominant service's records
    # of that shape are aggregated in bulk over the raw bytes (regex
    # findall on large inputs, a bytes.find loop otherwise) and skipped
    # in the per-line loop.
    lines = data.split(b"\n")
    if lines[-1] == b"":
        lines.pop()
    d = {}
    _int = int
    _find = bytes.find
    _rfind = bytes.rfind
    nlines = len(lines)

    sample = lines[:600] if nlines > 600 else lines
    tuples = []
    scount = {}
    hits = 0
    prev_s = None
    for line in sample:
        b3 = line[3]
        if b3 == 101:
            e = _find(line, b'"', 12)
            s = line[12:e]
            if line[e + 3] == 115:
                er = line[e + 12] == 101
                ms = _int(line[e + 21 + er:-1])
                flag = True
            else:
                ms = _int(line[e + 7:_find(line, b",", e + 7)])
                er = line[-5] == 101
                flag = False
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
            flag = False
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
            flag = False
        tuples.append((s, er, ms, flag))
        scount[s] = scount.get(s, 0) + 1
        if s == prev_s:
            hits += 1
        prev_s = s

    prefix = None
    dom_s = None
    if nlines >= 50000 and scount:
        dom_s = max(scount, key=scount.get)
        if scount[dom_s] * 20 >= len(sample) * 7:
            prefix = b'{"service":"' + dom_s + b'","status":"'
        else:
            dom_s = None

    ls = b"\x00"
    cnt = 0
    err = 0
    tot = 0
    mx = 0
    for s, er, ms, flag in tuples:
        if prefix is not None and flag and s == dom_s:
            continue
        if s == ls:
            cnt += 1
            err += er
            tot += ms
            if ms > mx:
                mx = ms
        else:
            if cnt:
                try:
                    g = d[ls]
                    g[0] += cnt
                    g[1] += err
                    g[2] += tot
                    if mx > g[3]:
                        g[3] = mx
                except KeyError:
                    d[ls] = [cnt, err, tot, mx]
            ls = s
            cnt = 1
            err = er
            tot = ms
            mx = ms

    if prefix is not None:
        import re
        pat = re.compile(rb'\{"service":"' + re.escape(dom_s) + rb'","status":"(?:ok|err)","ms":(\d+)\}')
        ms_list = pat.findall(data)
        dcnt = len(ms_list)
        if dcnt:
            derr = data.count(prefix + b"err")
            ints = list(map(_int, ms_list))
            dtot = sum(ints)
            dmax = max(ints)
            g = d.get(dom_s)
            if g is None:
                d[dom_s] = [dcnt, derr, dtot, dmax]
            else:
                g[0] += dcnt
                g[1] += derr
                g[2] += dtot
                if dmax > g[3]:
                    g[3] = dmax

    rest = lines[600:] if nlines > 600 else []
    if rest and hits * 4 < len(sample):
        if cnt:
            try:
                g = d[ls]
                g[0] += cnt
                g[1] += err
                g[2] += tot
                if mx > g[3]:
                    g[3] = mx
            except KeyError:
                d[ls] = [cnt, err, tot, mx]
            cnt = 0
        get = d.get
        for line in rest:
            if prefix is not None and line.startswith(prefix):
                continue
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
            g = get(s)
            if g is None:
                d[s] = [1, er, ms, ms]
            else:
                g[0] += 1
                g[1] += er
                g[2] += ms
                if ms > g[3]:
                    g[3] = ms
    else:
        for line in rest:
            if prefix is not None and line.startswith(prefix):
                continue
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
            if s == ls:
                cnt += 1
                err += er
                tot += ms
                if ms > mx:
                    mx = ms
            else:
                if cnt:
                    try:
                        g = d[ls]
                        g[0] += cnt
                        g[1] += err
                        g[2] += tot
                        if mx > g[3]:
                            g[3] = mx
                    except KeyError:
                        d[ls] = [cnt, err, tot, mx]
                ls = s
                cnt = 1
                err = er
                tot = ms
                mx = ms
        if cnt:
            try:
                g = d[ls]
                g[0] += cnt
                g[1] += err
                g[2] += tot
                if mx > g[3]:
                    g[3] = mx
            except KeyError:
                d[ls] = [cnt, err, tot, mx]

    parts = [b"%s,%d,%d,%d,%d" % (s, *d[s]) for s in sorted(d)]
    out = b"\n".join(parts)
    if out:
        out += b"\n"
    ofd = os.open(outp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    view = memoryview(out)
    while view:
        nw = os.write(ofd, view)
        view = view[nw:]
    os.close(ofd)
    os._exit(0)


main()

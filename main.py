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

    # Byte-level parse. Service names use only A-Z, a-z, 0-9 and . _ : / -,
    # so '"' occurs solely as JSON syntax. Each record has one of six key
    # orders; the first key's second byte (line[3]) selects the shape and
    # every field then sits at a fixed offset from a quote located with
    # bytes.find. Status is read from its own value token only, so service
    # names containing err, ok, ms or status cannot leak into the counts.
    # Aggregation keeps run-length locals for the current service and
    # merges them into a [count, err, sum, max] dict entry on change.
    d = {}
    _int = int
    _find = bytes.find
    _rfind = bytes.rfind
    lines = data.split(b"\n")
    if lines[-1] == b"":
        lines.pop()
    ls = b"\x00"
    cnt = 0
    err = 0
    tot = 0
    mx = 0
    for line in lines:
        if line[3] == 101:
            e = _find(line, b'"', 12)
            if line[e + 3] == 115:
                s = line[12:e]
                er = line[e + 12] == 101
                ms = _int(line[e + 21 + er:-1])
            else:
                s = line[12:e]
                ms = _int(line[e + 7:_find(line, b",", e + 7)])
                er = line[-5] == 101
        elif line[3] == 116:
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

    parts = []
    ap = parts.append
    for s in sorted(d):
        c, er, t, m = d[s]
        ap(b"%s,%d,%d,%d,%d" % (s, c, er, t, m))
    out = b"\n".join(parts)
    if out:
        out += b"\n"
    ofd = os.open(outp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    view = memoryview(out)
    while view:
        n = os.write(ofd, view)
        view = view[n:]
    os.close(ofd)
    os._exit(0)


main()

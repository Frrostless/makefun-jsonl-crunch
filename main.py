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

    d = {}
    _int = int
    ls = None
    le = None
    lines = data.split(b"\n")
    if lines[-1] == b"":
        lines.pop()
    for line in lines:
        p = line.split(b'"')
        if p[1][1] == 101 and p[5][0] == 115:
            s = p[3]
            ms = _int(p[10][1:-1])
            er = 1 if p[7][0] == 101 else 0
        else:
            s = b""
            er = 0
            ms = 0
            i = 1
            while i < 11:
                key = p[i]
                if key[0] == 109:
                    ms = _int(p[i + 1][1:-1])
                    i += 2
                elif key[1] == 101:
                    s = p[i + 2]
                    i += 4
                else:
                    er = 1 if p[i + 2][0] == 101 else 0
                    i += 4
        if s == ls:
            e = le
        else:
            try:
                e = d[s]
            except KeyError:
                e = [0, 0, 0, 0]
                d[s] = e
            ls = s
            le = e
        e[0] += 1
        e[1] += er
        e[2] += ms
        if ms > e[3]:
            e[3] = ms

    out = b"\n".join(
        b"%s,%d,%d,%d,%d" % (s, e[0], e[1], e[2], e[3])
        for s, e in sorted(d.items())
    )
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

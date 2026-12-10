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

    # Service names use only A-Z, a-z, 0-9 and . _ : / -, so the bytes
    # " { } occur solely as JSON syntax and can be deleted in one C pass.
    # Each record then reads service:NAME,status:ok|err,ms:N in some order.
    data = data.translate(None, b'"{}')
    d = {}
    dget = d.get
    _int = int
    ls = None
    le = None
    lines = data.split(b"\n")
    if lines[-1] == b"":
        lines.pop()
    _split = bytes.split
    for line in lines:
        p = _split(line, b",")
        p0 = p[0]
        if p0[1] == 101 and p[1][1] == 116:
            s = p0[8:]
            er = p[1][7] == 101
            ms = _int(p[2][3:])
        else:
            s = b""
            er = False
            ms = 0
            for pc in p:
                if pc[0] == 109:
                    ms = _int(pc[3:])
                elif pc[1] == 101:
                    s = pc[8:]
                else:
                    er = pc[7] == 101
        if s == ls:
            e = le
        else:
            e = dget(s)
            if e is None:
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

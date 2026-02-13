
import sys

def emit_lines(lines, chunk_size=10000):
    buf = []
    for ln in lines:
        buf.append(ln)
        if len(buf) >= chunk_size:
            sys.stdout.writelines(buf)
            buf.clear()
    if buf:
        sys.stdout.writelines(buf)

def case1():
    # Large, p=0, only calm constraints; big even cycle (bipartite) with one sigil.
    n = 200000
    m = 200000
    p = k = r = q = 0
    sys.stdout.write(f"{n} {m} {p} {k} {r} {q}\n")

    def edges():
        for i in range(1, n):
            yield f"{i} {i+1} 0\n"
        yield f"1 {n} 0\n"
    emit_lines(edges())

def case2():
    # Large odd cycle for sigil 0 => impossible (tests bipartite detection for calm).
    n = 200000
    m = 200000
    p = k = r = q = 0
    sys.stdout.write(f"{n} {m} {p} {k} {r} {q}\n")

    def edges():
        # odd cycle on 1..199999 (length 199999)
        for i in range(1, 199999):
            yield f"{i} {i+1} 0\n"
        yield "199999 1 0\n"
        # extra unrelated edge (sigil 1)
        yield "199999 200000 1\n"
    emit_lines(edges())

def case3():
    # Huge silent component (all connected by silent corridors), many glyph doors inside it => self-loops after contraction => impossible.
    n = 200000
    m = 200000
    p = 199999
    k = r = q = 0
    sys.stdout.write(f"{n} {m} {p} {k} {r} {q}\n")

    def edges():
        for i in range(1, m + 1):
            u = (i * 37) % n + 1
            v = (i * 91) % n + 1
            if u == v:
                v = v % n + 1
            c = i & 1
            yield f"{u} {v} {c}\n"
    emit_lines(edges())

    def silent():
        for i in range(1, n):
            yield f"{i} {i+1}\n"
    emit_lines(silent())

def case4():
    # Many components; no sigil-1 glyph doors, but many pacts referencing role[*][1] causing contradiction.
    n = 200000
    m = 100000
    p = 100000
    k = q = 0
    r = 200000
    sys.stdout.write(f"{n} {m} {p} {k} {r} {q}\n")

    def edges():
        for i in range(1, 100000):
            yield f"{2*i} {2*(i+1)-1} 0\n"
        yield "200000 1 0\n"
    emit_lines(edges())

    def silent():
        for i in range(1, 100001):
            yield f"{2*i-1} {2*i}\n"
    emit_lines(silent())

    def pacts():
        for i in range(1, 100001):
            a = 2 * i - 1
            yield f"{a} 0 {a} 1 0\n"
        for i in range(1, 100000):
            a = 2 * i - 1
            b = 2 * (i + 1) - 1
            yield f"{a} 1 {b} 1 0\n"
        yield "1 1 199999 1 1\n"
    emit_lines(pacts())

def case5():
    # Edict vacuity: many conflicting edicts on chambers with NO incident edges for that sigil must be ignored.
    # Here, chambers 50002..100000 belong to the same silent component as chambers 1..50000, but only 1..50000
    # are incident to sigil-0 glyph doors. Conflicting edicts on 50002..100000 for sigil 0 must be ignored.
    n = 200000
    m = 100000
    # 3 silent components: [1..100000], [100001..150000], [150001..200000]
    p = (100000 - 1) + (50000 - 1) + (50000 - 1)  # 199997
    k = 200000
    r = q = 0
    sys.stdout.write(f"{n} {m} {p} {k} {r} {q}\n")

    # Glyph doors: only nodes 1..50000 in component A have sigil-0 incidence.
    # 50k edges A->B, 50k edges A->C.
    def edges():
        for i in range(1, 50001):
            yield f"{i} {100000 + i} 0\n"  # B: 100001..150000
        for i in range(1, 50001):
            yield f"{i} {150000 + i} 0\n"  # C: 150001..200000
    emit_lines(edges())

    def silent():
        # Component A: 1..100000
        for i in range(1, 100000):
            yield f"{i} {i+1}\n"
        # Component B: 100001..150000
        for i in range(100001, 150000):
            yield f"{i} {i+1}\n"
        # Component C: 150001..200000
        for i in range(150001, 200000):
            yield f"{i} {i+1}\n"
    emit_lines(silent())

    def edicts():
        # Vacuous (for sigil 0) chambers: 50002..100000 (no sigil-0 incident edges)
        # Add conflicting constraints that MUST be ignored if implemented correctly.
        for x in range(50002, 100001):
            yield f"{x} 0 0\n"
            yield f"{x} 0 1\n"  # conflicting but vacuous
            yield f"{x} 1 0\n"
            yield f"{x} 1 1\n"  # conflicting but vacuous (sigil 1 has no edges at all)
        # Non-vacuous edicts (sigil 0)
        yield "1 0 0\n"         # out of 1
        yield "100001 0 1\n"    # into 100001
        yield "2 0 0\n"         # out of 2
        yield "100002 0 1\n"    # into 100002
    emit_lines(edicts())

def case6():
    # Parallel edges + locks: locks force an orientation that creates a length-2 path => violates calm.
    n = 200000
    m = 200000
    p = k = r = 0
    q = 200000
    sys.stdout.write(f"{n} {m} {p} {k} {r} {q}\n")

    def edges():
        for _ in range(100000):
            yield "1 2 0\n"
        for _ in range(100000):
            yield "2 3 0\n"
    emit_lines(edges())

    def locks():
        for i in range(1, m + 1):
            yield f"{i} 0\n"
    emit_lines(locks())

def case7():
    # Lexicographic test: connected bipartite sigil-0 graph; two valid global flips exist.
    # Reversing the first edge (2 1) punishes solvers that fix an arbitrary root-side and don't minimize lexicographically.
    n = 200000
    m = 200000
    p = k = r = q = 0
    sys.stdout.write(f"{n} {m} {p} {k} {r} {q}\n")

    def edges():
        yield "2 1 0\n"
        for i in range(2, 200000):
            yield f"{i} {i+1} 0\n"
        yield "1 2 0\n"  # extra parallel edge to reach m=200000
    emit_lines(edges())

def case8():
    # m=0 but huge r: parity-only contradiction deep in a long chain.
    n = 200000
    m = 0
    p = 0
    k = 0
    r = 200000
    q = 0
    sys.stdout.write(f"{n} {m} {p} {k} {r} {q}\n")

    def pacts():
        for i in range(1, 200000):
            yield f"{i} 0 {i+1} 0 0\n"
        yield "1 0 200000 0 1\n"
    emit_lines(pacts())

def case9():
    # Full mixed large satisfiable instance:
    # - Many silent components (pairs)
    # - 200k glyph edges split across both sigils in even cycles
    # - 100k edicts consistent with bipartition
    # - 200k pacts tying sigils and shifting across components
    # - 50k locks
    n = 200000
    m = 200000
    p = 100000
    k = 100000
    r = 200000
    q = 50000
    sys.stdout.write(f"{n} {m} {p} {k} {r} {q}\n")

    def edges():
        for i in range(1, 100000):
            yield f"{2*i-1} {2*(i+1)-1} 0\n"
        yield "199999 1 0\n"
        for i in range(1, 100000):
            yield f"{2*i} {2*(i+1)} 1\n"
        yield "200000 2 1\n"
    emit_lines(edges())

    def silent():
        for i in range(1, 100001):
            yield f"{2*i-1} {2*i}\n"
    emit_lines(silent())

    def edicts():
        for i in range(1, 100001):
            if i & 1:
                yield f"{2*i-1} 0 0\n"
            else:
                yield f"{2*i} 1 1\n"
    emit_lines(edicts())

    def pacts():
        for i in range(1, 100001):
            a = 2 * i - 1
            yield f"{a} 0 {a} 1 0\n"
        for i in range(1, 100000):
            a = 2 * i - 1
            b = 2 * (i + 1)
            yield f"{a} 0 {b} 1 1\n"
        yield "199999 0 2 1 1\n"
    emit_lines(pacts())

    def locks():
        for idx in range(1, 100000, 2):  # 50000 locks
            yield f"{idx} 0\n"
    emit_lines(locks())

def case10():
    # Partial contraction with many components of size 10; includes many intra-component glyph doors => impossible.
    n = 200000
    comps = 20000
    p = comps * 9  # 180000
    m = 200000
    k = r = q = 0
    sys.stdout.write(f"{n} {m} {p} {k} {r} {q}\n")

    def edges():
        for i in range(1, 50001):
            blk = (i % comps) + 1
            start = 10 * (blk - 1) + 1
            u = start
            v = start + (i % 9) + 1
            c = i & 1
            yield f"{u} {v} {c}\n"
        for i in range(1, 150001):
            blk1 = (i % comps) + 1
            blk2 = (blk1 % comps) + 1
            u = 10 * (blk1 - 1) + 1
            v = 10 * (blk2 - 1) + 1
            c = (i >> 3) & 1
            yield f"{u} {v} {c}\n"
    emit_lines(edges())

    def silent():
        for blk in range(1, comps + 1):
            start = 10 * (blk - 1) + 1
            for j in range(0, 9):
                yield f"{start + j} {start + j + 1}\n"
    emit_lines(silent())

def main():
    sys.stdout.write("Test Cases:\n")
    cases = [case1, case2, case3, case4, case5, case6, case7, case8, case9, case10]
    for i, fn in enumerate(cases, 1):
        sys.stdout.write(f"Input {i}:\n")
        fn()
        if i != len(cases):
            sys.stdout.write("\n")

if __name__ == "__main__":
    main()

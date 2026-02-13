
import sys
import re

INT_RE = re.compile(r"^[+-]?\d+$")

def is_int_token(tok: str) -> bool:
    return bool(INT_RE.match(tok))

def parse_int(tok: str) -> int:
    if not is_int_token(tok):
        raise ValueError("not an int token")
    return int(tok)

def validate_instance(lines, idx):
    # Returns (ok, next_idx)
    if idx >= len(lines) or lines[idx].strip() == "":
        return (False, idx)

    parts = lines[idx].split()
    if len(parts) != 6:
        return (False, idx)

    try:
        n, m, p, k, r, q = map(parse_int, parts)
    except ValueError:
        return (False, idx)

    LIM = 2 * 10**5
    if not (2 <= n <= LIM):
        return (False, idx)
    for val in (m, p, k, r, q):
        if not (0 <= val <= LIM):
            return (False, idx)

    # If m == 0 then q must be 0 (lock indices are 1..m)
    if m == 0 and q != 0:
        return (False, idx)

    idx += 1

    def need_line():
        nonlocal idx
        if idx >= len(lines) or lines[idx].strip() == "":
            return None
        line = lines[idx]
        idx += 1
        return line

    def is_bit(x: int) -> bool:
        return x == 0 or x == 1

    # m glyph doors: u v c
    for _ in range(m):
        line = need_line()
        if line is None:
            return (False, idx)
        parts = line.split()
        if len(parts) != 3:
            return (False, idx)
        try:
            u, v, c = map(parse_int, parts)
        except ValueError:
            return (False, idx)
        if not (1 <= u <= n and 1 <= v <= n):
            return (False, idx)
        if not is_bit(c):
            return (False, idx)

    # p silent corridors: a b
    for _ in range(p):
        line = need_line()
        if line is None:
            return (False, idx)
        parts = line.split()
        if len(parts) != 2:
            return (False, idx)
        try:
            a, b = map(parse_int, parts)
        except ValueError:
            return (False, idx)
        if not (1 <= a <= n and 1 <= b <= n):
            return (False, idx)

    # k edicts: x c t
    for _ in range(k):
        line = need_line()
        if line is None:
            return (False, idx)
        parts = line.split()
        if len(parts) != 3:
            return (False, idx)
        try:
            x, c, t = map(parse_int, parts)
        except ValueError:
            return (False, idx)
        if not (1 <= x <= n):
            return (False, idx)
        if not (is_bit(c) and is_bit(t)):
            return (False, idx)

    # r pacts: a c_a b c_b w
    for _ in range(r):
        line = need_line()
        if line is None:
            return (False, idx)
        parts = line.split()
        if len(parts) != 5:
            return (False, idx)
        try:
            a, ca, b, cb, w = map(parse_int, parts)
        except ValueError:
            return (False, idx)
        if not (1 <= a <= n and 1 <= b <= n):
            return (False, idx)
        if not (is_bit(ca) and is_bit(cb) and is_bit(w)):
            return (False, idx)

    # q locks: i b
    for _ in range(q):
        line = need_line()
        if line is None:
            return (False, idx)
        parts = line.split()
        if len(parts) != 2:
            return (False, idx)
        try:
            i_edge, b = map(parse_int, parts)
        except ValueError:
            return (False, idx)
        if not (1 <= i_edge <= m):
            return (False, idx)
        if not is_bit(b):
            return (False, idx)

    return (True, idx)

def main():
    lines = sys.stdin.read().splitlines()

    # Allow trailing blank lines only
    while lines and lines[-1].strip() == "":
        lines.pop()

    if not lines:
        print("False")
        return

    # Disallow leading blank lines
    if lines[0].strip() == "":
        print("False")
        return

    idx = 0
    first = lines[0].split()

    # Support two formats:
    # 1) No T: instances concatenated until EOF, each starts with 6 ints.
    # 2) With T: first line is a single int T, followed by exactly T instances.
    use_T = False
    T = None
    if len(first) == 1:
        try:
            T = parse_int(first[0])
        except ValueError:
            print("False")
            return
        if T <= 0:
            print("False")
            return
        use_T = True
        idx = 1
        # Disallow blank line immediately after T (strict)
        if idx < len(lines) and lines[idx].strip() == "":
            print("False")
            return

    if use_T:
        for _ in range(T):
            if idx >= len(lines) or lines[idx].strip() == "":
                print("False")
                return
            ok, idx2 = validate_instance(lines, idx)
            if not ok:
                print("False")
                return
            idx = idx2
        # No extra non-empty content allowed
        if idx != len(lines):
            print("False")
            return
        print("True")
        return

    # No-T mode: parse instances until EOF
    while idx < len(lines):
        if lines[idx].strip() == "":
            print("False")
            return
        ok, idx2 = validate_instance(lines, idx)
        if not ok:
            print("False")
            return
        idx = idx2

    print("True")

if __name__ == "__main__":
    main()

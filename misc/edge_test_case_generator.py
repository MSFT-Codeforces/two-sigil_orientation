
# Generates 15 edge test cases for "Two-Sigil Orientation"
# Prints in the required format:
# Test Cases:
# Input 1:
# <case1>
# ...
# Input 15:
# <case15>

from typing import List, Tuple

def make_case(
    n: int, m: int, p: int, k: int, r: int, q: int,
    glyph: List[Tuple[int, int, int]],
    silent: List[Tuple[int, int]],
    edicts: List[Tuple[int, int, int]],
    pacts: List[Tuple[int, int, int, int, int]],
    locks: List[Tuple[int, int]],
) -> str:
    assert m == len(glyph)
    assert p == len(silent)
    assert k == len(edicts)
    assert r == len(pacts)
    assert q == len(locks)

    out = []
    out.append(f"{n} {m} {p} {k} {r} {q}")
    for u, v, c in glyph:
        out.append(f"{u} {v} {c}")
    for a, b in silent:
        out.append(f"{a} {b}")
    for x, c, t in edicts:
        out.append(f"{x} {c} {t}")
    for a, ca, b, cb, w in pacts:
        out.append(f"{a} {ca} {b} {cb} {w}")
    for i, b in locks:
        out.append(f"{i} {b}")
    return "\n".join(out)

cases = []

# 1) m=0 but parity pact is self-contradiction (role xor role = 1) => must output NO
cases.append(make_case(
    n=2, m=0, p=0, k=0, r=1, q=0,
    glyph=[],
    silent=[],
    edicts=[],
    pacts=[(1, 0, 1, 0, 1)],
    locks=[]
))

# 2) Intra-component glyph door: endpoints connected by silent corridor => self-loop after contraction => NO
cases.append(make_case(
    n=2, m=1, p=1, k=0, r=0, q=0,
    glyph=[(1, 2, 0)],
    silent=[(1, 2)],
    edicts=[],
    pacts=[],
    locks=[]
))

# 3) Odd cycle (triangle) all sigil 0, p=0 => impossible (not bipartite) => NO
cases.append(make_case(
    n=3, m=3, p=0, k=0, r=0, q=0,
    glyph=[(1, 2, 0), (2, 3, 0), (3, 1, 0)],
    silent=[],
    edicts=[],
    pacts=[],
    locks=[]
))

# 4) Even cycle (square) all sigil 0 => satisfiable; tests calm correctness and bipartite handling
cases.append(make_case(
    n=4, m=4, p=0, k=0, r=0, q=0,
    glyph=[(1, 2, 0), (2, 3, 0), (3, 4, 0), (4, 1, 0)],
    silent=[],
    edicts=[],
    pacts=[],
    locks=[]
))

# 5) Parallel edges (duplicates) same sigil between same endpoints + edict + lock (consistent)
cases.append(make_case(
    n=2, m=3, p=0, k=1, r=0, q=1,
    glyph=[(1, 2, 1), (1, 2, 1), (1, 2, 1)],
    silent=[],
    edicts=[(1, 1, 0)],  # all sigil-1 incident to chamber 1 must be oriented out of 1
    pacts=[],
    locks=[(2, 0)]       # edge 2 must be u->v i.e., 1->2
))

# 6) Two sigils between same endpoints; should not conflate role[.][0] and role[.][1]
cases.append(make_case(
    n=2, m=2, p=0, k=0, r=0, q=0,
    glyph=[(1, 2, 0), (1, 2, 1)],
    silent=[],
    edicts=[],
    pacts=[],
    locks=[]
))

# 7) Vacuous edict: chamber 1 has no incident sigil-0 edges, but its silent-component does via chamber 2
cases.append(make_case(
    n=3, m=1, p=1, k=1, r=0, q=0,
    glyph=[(2, 3, 0)],
    silent=[(1, 2)],       # comp(1)=comp(2)
    edicts=[(1, 0, 1)],     # vacuous: chamber 1 has no sigil-0 incident edges
    pacts=[],
    locks=[]
))

# 8) Conflicting edicts on same (chamber, sigil) where chamber has incident edges => NO
cases.append(make_case(
    n=2, m=1, p=0, k=2, r=0, q=0,
    glyph=[(1, 2, 0)],
    silent=[],
    edicts=[(1, 0, 0), (1, 0, 1)],
    pacts=[],
    locks=[]
))

# 9) Two chambers in same silent component, both non-vacuous edicts forcing opposite directions => NO
cases.append(make_case(
    n=4, m=2, p=1, k=2, r=0, q=0,
    glyph=[(1, 3, 0), (2, 4, 0)],
    silent=[(1, 2)],  # comp(1)=comp(2)
    edicts=[(1, 0, 0), (2, 0, 1)],  # out of 1 vs into 2 (both have incident sigil-0)
    pacts=[],
    locks=[]
))

# 10) Pact contradicting mandatory edge constraint for same sigil (edge implies XOR=1, pact forces XOR=0) => NO
cases.append(make_case(
    n=2, m=1, p=0, k=0, r=1, q=0,
    glyph=[(1, 2, 0)],
    silent=[],
    edicts=[],
    pacts=[(1, 0, 2, 0, 0)],
    locks=[]
))

# 11) Cross-sigil parity within the same component (comp(a)=comp(b), c_a!=c_b)
#     plus both sigils incident to make roles meaningful.
cases.append(make_case(
    n=3, m=2, p=0, k=0, r=1, q=0,
    glyph=[(1, 2, 0), (1, 3, 1)],
    silent=[],
    edicts=[],
    pacts=[(1, 0, 1, 1, 1)],  # role[comp(1)][0] xor role[comp(1)][1] = 1
    locks=[]
))

# 12) Conflicting locks on the same edge => NO
cases.append(make_case(
    n=2, m=1, p=0, k=0, r=0, q=2,
    glyph=[(1, 2, 1)],
    silent=[],
    edicts=[],
    pacts=[],
    locks=[(1, 0), (1, 1)]
))

# 13) Lock contradicts an edict (tests bit-to-direction mapping)
cases.append(make_case(
    n=2, m=1, p=0, k=1, r=0, q=1,
    glyph=[(1, 2, 1)],
    silent=[],
    edicts=[(1, 1, 0)],  # requires 1->2 (bit 0)
    pacts=[],
    locks=[(1, 1)]       # forces 2->1 (bit 1)
))

# 14) Lexicographic flip: trying s1=0 makes calm impossible due to locked second edge; must set s1=1.
cases.append(make_case(
    n=3, m=2, p=0, k=0, r=0, q=1,
    glyph=[(1, 2, 0), (2, 3, 0)],
    silent=[],
    edicts=[],
    pacts=[],
    locks=[(2, 0)]  # forces edge2: 2->3; then edge1 cannot be 1->2
))

# 15) Larger stress: many silent components (pairs), many glyph edges, many redundant pacts.
n = 60000
num_comps = n // 2
m = num_comps - 1          # 29999
p = num_comps              # 30000
r = num_comps - 1          # 29999

silent = [(2 * i - 1, 2 * i) for i in range(1, num_comps + 1)]
glyph = [(2 * i, 2 * (i + 1) - 1, 0) for i in range(1, num_comps)]  # connect comp i to comp i+1
pacts = [(2 * i, 0, 2 * (i + 1) - 1, 0, 1) for i in range(1, num_comps)]  # redundant but heavy

cases.append(make_case(
    n=n, m=m, p=p, k=0, r=r, q=0,
    glyph=glyph,
    silent=silent,
    edicts=[],
    pacts=pacts,
    locks=[]
))

print("Test Cases:")
for idx, case in enumerate(cases, 1):
    print(f"Input {idx}:")
    print(case)
    if idx != len(cases):
        print()

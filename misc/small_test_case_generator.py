
def make_cases():
    cases = []

    # 1) Minimal: m=0, no constraints -> should print YES and empty line
    cases.append("\n".join([
        "2 0 0 0 0 0"
    ]))

    # 2) Single glyph edge, no silent corridors, no constraints
    cases.append("\n".join([
        "2 1 0 0 0 0",
        "1 2 0"
    ]))

    # 3) Glyph door inside one silent component (self-loop after contraction) -> impossible
    cases.append("\n".join([
        "2 1 1 0 0 0",
        "1 2 1",
        "1 2"
    ]))

    # 4) Odd cycle for sigil 0 (non-bipartite) -> impossible
    cases.append("\n".join([
        "3 3 0 0 0 0",
        "1 2 0",
        "2 3 0",
        "3 1 0"
    ]))

    # 5) Even cycle for sigil 1 (bipartite) -> should be satisfiable unless bugs
    cases.append("\n".join([
        "4 4 0 0 0 0",
        "1 2 1",
        "2 3 1",
        "3 4 1",
        "4 1 1"
    ]))

    # 6) Parallel edges (same sigil) between same components
    cases.append("\n".join([
        "2 3 0 0 0 0",
        "1 2 0",
        "1 2 0",
        "1 2 0"
    ]))

    # 7) Same endpoints but different sigils
    cases.append("\n".join([
        "2 2 0 0 0 0",
        "1 2 0",
        "1 2 1"
    ]))

    # 8) Vacuous edict: chamber has no incident glyph door of that sigil
    cases.append("\n".join([
        "3 1 0 1 0 0",
        "1 2 0",
        "3 1 1"
    ]))

    # 9) Conflicting edicts on same (x,c) and non-vacuous -> impossible
    cases.append("\n".join([
        "2 1 0 2 0 0",
        "1 2 1",
        "1 1 0",
        "1 1 1"
    ]))

    # 10) Two chambers in same silent component:
    #     edict on chamber 1 is vacuous, edict on chamber 2 is non-vacuous (should NOT conflict)
    cases.append("\n".join([
        "3 1 1 2 0 0",
        "2 3 0",
        "1 2",
        "1 0 0",
        "2 0 1"
    ]))

    # 11) Parity pact self-constraint with w=1 (same comp and same sigil) -> impossible
    cases.append("\n".join([
        "2 1 0 0 1 0",
        "1 2 0",
        "1 0 1 0 1"
    ]))

    # 12) Cross-sigil pact inside same component, with no glyph edges at all (roles still exist)
    cases.append("\n".join([
        "2 0 0 0 1 0",
        "1 0 1 1 1"
    ]))

    # 13) Conflicting manufacturer locks on the same edge -> impossible
    cases.append("\n".join([
        "2 1 0 0 0 2",
        "1 2 0",
        "1 0",
        "1 1"
    ]))

    # 14) Lock contradicts an edict-forced orientation -> impossible
    cases.append("\n".join([
        "2 1 0 1 0 1",
        "1 2 0",
        "1 0 0",
        "1 1"
    ]))

    # 15) Lexicographic trap:
    #     If s1=0 then calm forces s2=1, but lock forces s2=0.
    #     So s1 must be 1. Catches greedy "always try 0" without feasibility check.
    cases.append("\n".join([
        "3 2 0 0 0 1",
        "1 2 0",
        "2 3 0",
        "2 0"
    ]))

    return cases


def main():
    cases = make_cases()
    print("Test Cases:")
    for i, tc in enumerate(cases, 1):
        print(f"Input {i}:")
        print(tc)
        if i != len(cases):
            print()

if __name__ == "__main__":
    main()

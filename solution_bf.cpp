#include <algorithm>
#include <iostream>
#include <numeric>
#include <queue>
#include <string>
#include <utility>
#include <vector>

using namespace std;

struct Dsu {
    vector<int> parent;
    vector<int> size;

    explicit Dsu(int n = 0) {
        parent.resize(n + 1);
        size.assign(n + 1, 1);
        iota(parent.begin(), parent.end(), 0);
    }

    int findSet(int v) {
        if (parent[v] == v) {
            return v;
        }
        parent[v] = findSet(parent[v]);
        return parent[v];
    }

    void unionSets(int a, int b) {
        a = findSet(a);
        b = findSet(b);
        if (a == b) {
            return;
        }
        if (size[a] < size[b]) {
            swap(a, b);
        }
        parent[b] = a;
        size[a] += size[b];
    }
};

struct GlyphEdge {
    int u;
    int v;
    int c;
};

struct Edict {
    int x;
    int c;
    int t;
};

struct PactRaw {
    int a;
    int ca;
    int b;
    int cb;
    int w;
};

static bool checkParitySystem(
    const vector<vector<pair<int, int>>> &parityAdj,
    const vector<int> &fixedValue
) {
    int varCount = (int)parityAdj.size();
    vector<int> value(varCount, -1);
    for (int i = 0; i < varCount; i++) {
        if (fixedValue[i] != -1) {
            value[i] = fixedValue[i];
        }
    }

    vector<char> processed(varCount, 0);
    queue<int> q;

    auto bfsFrom = [&](int start) -> bool {
        while (!q.empty()) {
            q.pop();
        }
        q.push(start);
        processed[start] = 1;

        while (!q.empty()) {
            int v = q.front();
            q.pop();

            // value[v] must be assigned before propagation.
            if (value[v] == -1) {
                value[v] = 0;
            }

            for (const auto &e : parityAdj[v]) {
                int to = e.first;
                int w = e.second;
                int expected = value[v] ^ w;

                if (value[to] == -1) {
                    value[to] = expected;
                } else if (value[to] != expected) {
                    return false;
                }

                if (!processed[to]) {
                    processed[to] = 1;
                    q.push(to);
                }
            }
        }
        return true;
    };

    // First, propagate from all variables that are already fixed.
    for (int i = 0; i < varCount; i++) {
        if (value[i] != -1 && !processed[i]) {
            if (!bfsFrom(i)) {
                return false;
            }
        }
    }

    // Then, for any remaining component, arbitrarily pick 0.
    for (int i = 0; i < varCount; i++) {
        if (!processed[i]) {
            if (value[i] == -1) {
                value[i] = 0;
            }
            if (!bfsFrom(i)) {
                return false;
            }
        }
    }

    return true;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m, p, k, r, qLocks;
    cin >> n >> m >> p >> k >> r >> qLocks;

    vector<GlyphEdge> edges(m);
    for (int i = 0; i < m; i++) {
        cin >> edges[i].u >> edges[i].v >> edges[i].c;
    }

    Dsu dsu(n);
    for (int i = 0; i < p; i++) {
        int a, b;
        cin >> a >> b;
        dsu.unionSets(a, b);
    }

    // Build component ids after processing silent corridors.
    vector<int> rootToId(n + 1, -1);
    vector<int> compOf(n + 1, -1);
    int compCount = 0;
    for (int v = 1; v <= n; v++) {
        int root = dsu.findSet(v);
        if (rootToId[root] == -1) {
            rootToId[root] = compCount++;
        }
        compOf[v] = rootToId[root];
    }

    // Precompute per-vertex, per-color incident glyph edges for edict checking.
    vector<vector<int>> incident0(n + 1), incident1(n + 1);
    for (int i = 0; i < m; i++) {
        int u = edges[i].u;
        int v = edges[i].v;
        if (edges[i].c == 0) {
            incident0[u].push_back(i);
            incident0[v].push_back(i);
        } else {
            incident1[u].push_back(i);
            incident1[v].push_back(i);
        }
    }

    vector<Edict> edicts(k);
    for (int i = 0; i < k; i++) {
        cin >> edicts[i].x >> edicts[i].c >> edicts[i].t;
    }

    vector<PactRaw> pactsRaw(r);
    for (int i = 0; i < r; i++) {
        cin >> pactsRaw[i].a >> pactsRaw[i].ca >> pactsRaw[i].b >> pactsRaw[i].cb >> pactsRaw[i].w;
    }

    vector<int> locked(m, -1);
    bool lockContradiction = false;
    for (int i = 0; i < qLocks; i++) {
        int idx, b;
        cin >> idx >> b;
        idx--; // to 0-based
        if (idx < 0 || idx >= m) {
            // Input is guaranteed valid by constraints; keep as correctness guard.
            lockContradiction = true;
            continue;
        }
        if (locked[idx] != -1 && locked[idx] != b) {
            lockContradiction = true;
        }
        locked[idx] = b;
    }

    if (lockContradiction) {
        cout << "NO\n";
        return 0;
    }

    int varCount = compCount * 2;

    // Build parity adjacency graph once (does not depend on door orientations).
    vector<vector<pair<int, int>>> parityAdj(varCount);
    for (const auto &pr : pactsRaw) {
        int va = compOf[pr.a] * 2 + pr.ca;
        int vb = compOf[pr.b] * 2 + pr.cb;
        int w = pr.w;
        parityAdj[va].push_back({vb, w});
        parityAdj[vb].push_back({va, w});
    }

    auto isOrientationValid = [&](const vector<int> &s) -> bool {
        // Check locks (redundant if we respect them during enumeration, but safe).
        for (int i = 0; i < m; i++) {
            if (locked[i] != -1 && locked[i] != s[i]) {
                return false;
            }
        }

        // Calm check: for each (component, sigil), cannot have both incoming and outgoing.
        vector<char> hasIn(varCount, 0), hasOut(varCount, 0);

        for (int i = 0; i < m; i++) {
            int u = edges[i].u, v = edges[i].v, c = edges[i].c;
            int cu = compOf[u], cv = compOf[v];
            if (cu == cv) {
                // After contraction this is a directed self-loop, which creates a length-2 path.
                return false;
            }

            int fromComp, toComp;
            if (s[i] == 0) {
                fromComp = cu;
                toComp = cv;
            } else {
                fromComp = cv;
                toComp = cu;
            }

            hasOut[fromComp * 2 + c] = 1;
            hasIn[toComp * 2 + c] = 1;
        }

        vector<int> fixedRole(varCount, -1);
        for (int v = 0; v < varCount; v++) {
            if (hasIn[v] && hasOut[v]) {
                return false;
            }
            if (hasOut[v]) {
                fixedRole[v] = 0;
            } else if (hasIn[v]) {
                fixedRole[v] = 1;
            }
        }

        // Check chamber edicts directly on original endpoints.
        for (const auto &e : edicts) {
            const vector<int> &incList = (e.c == 0 ? incident0[e.x] : incident1[e.x]);
            for (int edgeId : incList) {
                const auto &ge = edges[edgeId];
                bool outOfX;
                if (ge.u == e.x) {
                    outOfX = (s[edgeId] == 0); // u->v
                } else {
                    outOfX = (s[edgeId] == 1); // v->u, so from v (=x)
                }

                if (e.t == 0) {
                    if (!outOfX) {
                        return false;
                    }
                } else {
                    if (outOfX) {
                        return false;
                    }
                }
            }
        }

        // Check parity pacts are satisfiable with fixedRole values.
        return checkParitySystem(parityAdj, fixedRole);
    };

    // Enumerate all binary strings s of length m in lexicographic order,
    // respecting locks, and output the first valid one.
    vector<int> s(m, 0);
    vector<int> nextTry(m, 0);

    int pos = 0;
    while (true) {
        if (pos == m) {
            if (isOrientationValid(s)) {
                cout << "YES\n";
                string out;
                out.reserve(m);
                for (int i = 0; i < m; i++) {
                    out.push_back(char('0' + s[i]));
                }
                cout << out << "\n";
                return 0;
            }
            pos--;
            if (pos < 0) {
                break;
            }
            continue;
        }

        bool advanced = false;
        int startVal = nextTry[pos];
        for (int val = startVal; val <= 1; val++) {
            nextTry[pos] = val + 1;

            if (locked[pos] != -1 && locked[pos] != val) {
                continue;
            }

            s[pos] = val;
            pos++;
            if (pos < m) {
                nextTry[pos] = 0;
            }
            advanced = true;
            break;
        }

        if (!advanced) {
            nextTry[pos] = 0;
            pos--;
            if (pos < 0) {
                break;
            }
        }
    }

    cout << "NO\n";
    return 0;
}
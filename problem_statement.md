**Two-Sigil Orientation**

Time Limit: **1 seconds**

Memory Limit: **32 MB**

There are $n$ chambers numbered from $1$ to $n$ with two types of undirected connections:

1. **Silent corridors**: $p$ edges. You may traverse any number of silent corridors at any time.
2. **Glyph doors**: $m$ edges. Each glyph door must be permanently oriented in exactly one direction.  
   Door $i$ connects chambers $u_i$ and $v_i$ and has a sigil $c_i \in \{0,1\}$.

Traversing a glyph door in its allowed direction is a **glyph step** whose sigil is the door’s $c$.

An orientation of all glyph doors is called **calm** if:

- No explorer can make **two consecutive glyph steps with the same sigil**, even if they are allowed to traverse any number of silent corridors between those two glyph steps.

Equivalently, if you contract each connected component formed by silent corridors into a single node, then for each sigil $c$, in the directed graph consisting only of sigil-$c$ glyph doors between contracted components, there must be **no directed path of length $2$**.

Additionally, the orientation must satisfy all rules below.

### A) Chamber edicts
There are $k$ edicts. Each edict is $(x,c,t)$ where $x$ is a chamber, $c \in \{0,1\}$, $t \in \{0,1\}$:

- If $t=0$, then every sigil-$c$ glyph door incident to $x$ must be oriented **out of** $x$.
- If $t=1$, then every sigil-$c$ glyph door incident to $x$ must be oriented **into** $x$.

If chamber $x$ has no incident glyph doors of sigil $c$, this edict imposes no restriction.

### B) Parity pacts
There are $r$ pacts. Each pact is $(a,c_a,b,c_b,w)$ where $c_a,c_b,w \in \{0,1\}$.

Let $\text{comp}(v)$ be the connected component of $v$ using only silent corridors. For each component and each sigil, define its **role**:

- $\text{role}[V][c]=0$ means all sigil-$c$ glyph doors incident to component $V$ are oriented **out of** $V$.
- $\text{role}[V][c]=1$ means all sigil-$c$ glyph doors incident to component $V$ are oriented **into** $V$.

The pact enforces:
$$
\text{role}[\text{comp}(a)][c_a] \oplus \text{role}[\text{comp}(b)][c_b] = w.
$$

### C) Manufacturer locks
There are $q$ locks. Each lock is $(i,b)$ forcing the output bit of glyph door $i$ to be $b \in \{0,1\}$ (defined below).

### Output encoding
You must output a binary string $s$ of length $m$ describing the orientation of each glyph door:

- $s_i=0$ means door $i$ is oriented $u_i \to v_i$.
- $s_i=1$ means door $i$ is oriented $v_i \to u_i$.

Among all calm orientations satisfying all edicts, pacts, and locks, output the **lexicographically smallest** valid string (with `"0" < "1"`).

---

**Input Format:-**

The first line contains:
$n\ m\ p\ k\ r\ q$

Then:

- $m$ lines: $u_i\ v_i\ c_i$ for glyph doors ($i=1..m$)
- $p$ lines: $a_j\ b_j$ for silent corridors
- $k$ lines: $x\ c\ t$ for chamber edicts
- $r$ lines: $a\ c_a\ b\ c_b\ w$ for parity pacts
- $q$ lines: $i\ b$ for manufacturer locks

---

**Output Format:-**

- If no valid orientation exists, print:
  - `NO`
- Otherwise print:
  - `YES`
  - the lexicographically smallest valid binary string $s$ of length $m$ (print an empty line if $m=0$)

---

**Constraints:-**

- $2 \le n \le 2 \cdot 10^5$
- $0 \le m,p,k,r,q \le 2 \cdot 10^5$
- $1 \le u_i,v_i,a_j,b_j,x,a,b \le n$
- $c_i,c,t,c_a,c_b,w,b \in \{0,1\}$
- Sum of all input sizes fits within the limits above.

---
**Examples:-**
 - **Input:**
```
2 1 0 1 0 1
1 2 0
1 0 0
1 1
```

 - **Output:**
```
NO
```

 - **Input:**
```
3 2 0 0 0 1
1 2 0
2 3 0
2 0
```

 - **Output:**
```
YES
10
```

**Note:-**
In the first example, there is one sigil-$0$ glyph door between chambers $1$ and $2$. The edict $(x,c,t)=(1,0,0)$ forces this door to be oriented out of chamber $1$, i.e. $1 \to 2$, so the required output bit is $s_1=0$. However, the manufacturer lock $(i,b)=(1,1)$ forces $s_1=1$ (orientation $2 \to 1$). These requirements contradict, so no valid orientation exists and the answer is "NO".

In the first example, there are two sigil-$0$ glyph doors: $1\text{--}2$ and $2\text{--}3$, and there are no silent corridors. The lock $(2,0)$ fixes the second door to $s_2=0$, i.e. it must be oriented $2 \to 3$. Then chamber $2$ has an outgoing sigil-$0$ door, so to keep the orientation calm (no directed path of length $2$ using only sigil-$0$ doors), the other sigil-$0$ door incident to chamber $2$ must also be outgoing, i.e. $2 \to 1$, which corresponds to $s_1=1$. Therefore the unique calm solution is $s="10"$, which is also lexicographically smallest among valid strings.
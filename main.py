import os

COLS = 324


def build():
    max_nodes = COLS + 1 + 729 * 4 + 10
    L = [0] * max_nodes
    R = [0] * max_nodes
    U = [0] * max_nodes
    D = [0] * max_nodes
    C = [0] * max_nodes
    S = [0] * (COLS + 1)
    row_of = [-1] * max_nodes
    for i in range(COLS):
        L[i] = i - 1
        R[i] = i + 1
        U[i] = D[i] = C[i] = i
    L[0] = COLS
    R[COLS - 1] = COLS
    L[COLS] = COLS - 1
    R[COLS] = 0
    U[COLS] = D[COLS] = C[COLS] = COLS
    n = COLS + 1
    row_head = [-1] * 729
    for i in range(9):
        for j in range(9):
            b = (i // 3) * 3 + (j // 3)
            for d in range(9):
                r = (i * 9 + j) * 9 + d
                cols = (
                    i * 9 + j,
                    81 + i * 9 + d,
                    162 + j * 9 + d,
                    243 + b * 9 + d,
                )
                first = n
                for col in cols:
                    C[n] = col
                    row_of[n] = r
                    U[n] = U[col]
                    D[n] = col
                    D[U[col]] = n
                    U[col] = n
                    S[col] += 1
                    n += 1
                for k in range(4):
                    L[first + k] = first + ((k - 1) % 4)
                    R[first + k] = first + ((k + 1) % 4)
                row_head[r] = first
    return L, R, U, D, C, S, row_of, row_head


L0, R0, U0, D0, C0, S0, ROW_OF0, ROW_HEAD = build()


def solve_one(grid: str) -> str:
    L = L0[:]
    R = R0[:]
    U = U0[:]
    D = D0[:]
    C = C0[:]
    S = S0[:]
    row_of = ROW_OF0
    answer = []

    def cover(col):
        R[L[col]] = R[col]
        L[R[col]] = L[col]
        i = D[col]
        while i != col:
            j = R[i]
            while j != i:
                U[D[j]] = U[j]
                D[U[j]] = D[j]
                S[C[j]] -= 1
                j = R[j]
            i = D[i]

    def uncover(col):
        i = U[col]
        while i != col:
            j = L[i]
            while j != i:
                S[C[j]] += 1
                U[D[j]] = j
                D[U[j]] = j
                j = L[j]
            i = U[i]
        R[L[col]] = col
        L[R[col]] = col

    for cell, ch in enumerate(grid):
        if ch == "0":
            continue
        nd = ROW_HEAD[cell * 9 + (ord(ch) - 49)]
        j = nd
        while True:
            cover(C[j])
            j = R[j]
            if j == nd:
                break
        answer.append(nd)

    def search() -> bool:
        if R[COLS] == COLS:
            return True
        col = R[COLS]
        best = col
        best_s = S[col]
        while col != COLS:
            if S[col] < best_s:
                best_s = S[col]
                best = col
                if best_s <= 1:
                    break
            col = R[col]
        if best_s == 0:
            return False
        cover(best)
        r = D[best]
        while r != best:
            answer.append(r)
            j = R[r]
            while j != r:
                cover(C[j])
                j = R[j]
            if search():
                return True
            j = L[r]
            while j != r:
                uncover(C[j])
                j = L[j]
            answer.pop()
            r = D[r]
        uncover(best)
        return False

    if not search():
        raise ValueError("unsolved")

    out = ["0"] * 81
    for nd in answer:
        r = row_of[nd]
        out[r // 9] = str((r % 9) + 1)
    return "".join(out)


def solve_grid(grid: str) -> str:
    return solve_one(grid)


def main() -> None:
    indir = "/input" if os.path.isdir("/input") else "input"
    outdir = "/output" if os.path.isdir("/input") else "output"
    names = [n for n in os.listdir(indir) if n.endswith(".in")]
    if len(names) != 1:
        raise FileNotFoundError("expected one input")
    name = names[0]
    with open(os.path.join(indir, name), "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    n = int(lines[0])
    grids = lines[1:1 + n]
    out = "\n".join(solve_one(g) for g in grids) + "\n"
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, name[:-3] + ".out"), "w", encoding="utf-8", newline="\n") as f:
        f.write(out)


if __name__ == "__main__":
    main()

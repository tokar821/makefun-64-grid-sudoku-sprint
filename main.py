from __future__ import annotations

from pathlib import Path

FULL_MASK = 0x1FF

ROW_OF = [i // 9 for i in range(81)]
COL_OF = [i % 9 for i in range(81)]
BOX_OF = [(r // 3) * 3 + (c // 3) for r in range(9) for c in range(9)]
BIT_COUNT = [i.bit_count() for i in range(1 << 9)]
BIT_TO_DIGIT = {1 << i: i + 1 for i in range(9)}


def assign(
    pos: int,
    bit: int,
    board: list[int],
    rows: list[int],
    cols: list[int],
    boxes: list[int],
    trail: list[tuple[int, int]],
) -> None:
    board[pos] = BIT_TO_DIGIT[bit]
    rows[ROW_OF[pos]] |= bit
    cols[COL_OF[pos]] |= bit
    boxes[BOX_OF[pos]] |= bit
    trail.append((pos, bit))


def undo_to(
    size: int,
    board: list[int],
    rows: list[int],
    cols: list[int],
    boxes: list[int],
    trail: list[tuple[int, int]],
) -> None:
    while len(trail) > size:
        pos, bit = trail.pop()
        board[pos] = 0
        rows[ROW_OF[pos]] ^= bit
        cols[COL_OF[pos]] ^= bit
        boxes[BOX_OF[pos]] ^= bit


def search(
    positions: list[int],
    board: list[int],
    rows: list[int],
    cols: list[int],
    boxes: list[int],
    trail: list[tuple[int, int]],
) -> bool:
    frame_start = len(trail)

    while True:
        progress = False
        best_pos = -1
        best_mask = 0
        best_count = 10
        solved = True

        for pos in positions:
            if board[pos] != 0:
                continue

            solved = False
            mask = FULL_MASK & ~(rows[ROW_OF[pos]] | cols[COL_OF[pos]] | boxes[BOX_OF[pos]])
            count = BIT_COUNT[mask]

            if count == 0:
                undo_to(frame_start, board, rows, cols, boxes, trail)
                return False

            if count == 1:
                assign(pos, mask, board, rows, cols, boxes, trail)
                progress = True
            elif count < best_count:
                best_pos = pos
                best_mask = mask
                best_count = count

        if solved:
            return True

        if not progress:
            break

    branch_start = len(trail)
    mask = best_mask
    while mask:
        bit = mask & -mask
        mask ^= bit
        assign(best_pos, bit, board, rows, cols, boxes, trail)
        if search(positions, board, rows, cols, boxes, trail):
            return True
        undo_to(branch_start, board, rows, cols, boxes, trail)

    undo_to(frame_start, board, rows, cols, boxes, trail)
    return False


def solve_grid(grid: str) -> str:
    board = [0] * 81
    rows = [0] * 9
    cols = [0] * 9
    boxes = [0] * 9
    positions: list[int] = []

    for pos, ch in enumerate(grid):
        digit = ord(ch) - 48
        if digit == 0:
            positions.append(pos)
            continue

        bit = 1 << (digit - 1)
        r = ROW_OF[pos]
        c = COL_OF[pos]
        b = BOX_OF[pos]
        if (rows[r] | cols[c] | boxes[b]) & bit:
            raise ValueError("invalid sudoku grid")
        board[pos] = digit
        rows[r] |= bit
        cols[c] |= bit
        boxes[b] |= bit

    if positions and not search(positions, board, rows, cols, boxes, []):
        raise ValueError("unsolved sudoku grid")

    return "".join(chr(d + 48) for d in board)


def locate_io() -> tuple[Path, Path]:
    input_dir = Path("/input")
    output_dir = Path("/output")
    if input_dir.is_dir():
        return input_dir, output_dir
    return Path("input"), Path("output")


def main() -> None:
    input_dir, output_dir = locate_io()
    input_files = sorted(p for p in input_dir.iterdir() if p.is_file() and p.suffix == ".in")
    if len(input_files) != 1:
        raise FileNotFoundError("expected exactly one input file")

    in_file = input_files[0]
    out_file = output_dir / f"{in_file.stem}.out"
    output_dir.mkdir(parents=True, exist_ok=True)

    lines = in_file.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("empty input")

    count = int(lines[0])
    grids = lines[1:]
    if len(grids) != count:
        raise ValueError("input count does not match grid lines")

    solved = [solve_grid(grid) for grid in grids]
    out_file.write_text("\n".join(solved) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

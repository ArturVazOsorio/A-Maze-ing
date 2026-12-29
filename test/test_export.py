"""Unit tests for app.exporter hexadecimal maze output."""

from pathlib import Path

import pytest

from app.exporter import ExportError, export_maze
from mazegen import ALGORITHMS, MazeGenerator


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_export_generated_maze(tmp_path: Path, algorithm: str) -> None:
    """Verify exporting a real generated maze produces the exact 42 format."""
    gen = MazeGenerator(
        width=5,
        height=4,
        entry=(0, 0),
        exit_pos=(4, 3),
        perfect=True,
        seed=42,
        algorithm=algorithm,
    )
    gen.generate()

    out_file = tmp_path / f"maze_{algorithm.lower()}.txt"
    export_maze(
        str(out_file), gen.grid, gen.entry, gen.exit_pos, gen.solution
    )

    lines = out_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 4 + 1 + 3
    assert all(len(row) == 5 for row in lines[:4])
    assert lines[4] == ""
    assert lines[5] == "0,0"
    assert lines[6] == "4,3"
    assert len(gen.solution) > 0
    assert lines[7] == gen.solution


def test_export_hex_uppercase_and_empty_solution(tmp_path: Path) -> None:
    """Verify values 10..15 export as uppercase A..F with empty solution."""
    grid: list[list[int]] = [[10, 11, 12], [13, 14, 15]]
    out_file = tmp_path / "hex.txt"

    export_maze(str(out_file), grid, (0, 0), (2, 1), "")

    assert out_file.read_text(encoding="utf-8") == (
        "ABC\n"
        "DEF\n"
        "\n"
        "0,0\n"
        "2,1\n"
        "\n"
    )


def test_export_invalid_paths(tmp_path: Path) -> None:
    """Verify empty path, missing parent directory, and directory fail."""
    grid: list[list[int]] = [[15, 15], [15, 15]]

    with pytest.raises(ExportError):
        export_maze("", grid, (0, 0), (1, 1), "ES")

    with pytest.raises(ExportError):
        export_maze(
            str(tmp_path / "no_dir" / "maze.txt"), grid, (0, 0), (1, 1), "ES"
        )

    with pytest.raises(ExportError):
        export_maze(str(tmp_path), grid, (0, 0), (1, 1), "ES")


@pytest.mark.parametrize(
    ("grid", "entry", "exit_pos", "solution"),
    [
        ([], (0, 0), (1, 1), "ES"),
        ([[15, 15], [15]], (0, 0), (1, 1), "ES"),
        ([[16, 0], [0, 0]], (0, 0), (1, 1), "ES"),
        ([[-1, 0], [0, 0]], (0, 0), (1, 1), "ES"),
        ([[15, 15], [15, 15]], (0, 0), (1, 1), "NESWX"),
        ([[15, 15], [15, 15]], (5, 0), (1, 1), "ES"),
        ([[15, 15], [15, 15]], (0, 0), (0, -1), "ES"),
        ([[True, False], [0, 0]], (0, 0), (1, 1), "ES"),
    ],
)
def test_export_invalid_inputs(
    tmp_path: Path,
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    solution: str,
) -> None:
    """Verify invalid grids, coordinates, and directions raise ExportError."""
    out_file = tmp_path / "out.txt"

    with pytest.raises(ExportError):
        export_maze(str(out_file), grid, entry, exit_pos, solution)

    assert not out_file.exists()

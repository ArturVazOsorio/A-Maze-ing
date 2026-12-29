"""Integration tests validating generated mazes with maze_analyzer."""

from pathlib import Path

import pytest

import maze_analyzer
from app.exporter import export_maze
from mazegen import ALGORITHMS, MazeGenerator


def _export_generated(
    tmp_path: Path,
    width: int,
    height: int,
    perfect: bool,
    algorithm: str,
    seed: int = 42,
) -> Path:
    """Generate a maze and export it to a temporary output file."""
    gen = MazeGenerator(
        width=width,
        height=height,
        entry=(0, 0),
        exit_pos=(width - 1, height - 1),
        perfect=perfect,
        seed=seed,
        algorithm=algorithm,
    )
    gen.generate()
    mode = "perfect" if perfect else "imperfect"
    out_path = tmp_path / f"{algorithm.lower()}_{mode}_{width}x{height}.txt"
    export_maze(
        output_file=str(out_path),
        grid=gen.grid,
        entry=gen.entry,
        exit_pos=gen.exit_pos,
        solution=gen.solution,
    )
    return out_path


@pytest.mark.parametrize("algorithm", ALGORITHMS)
@pytest.mark.parametrize(("width", "height"), [(12, 9), (15, 15), (20, 15)])
def test_analyzer_perfect_mazes(
    tmp_path: Path, algorithm: str, width: int, height: int
) -> None:
    """Verify maze_analyzer accepts perfect mazes for all algorithms."""
    path = _export_generated(
        tmp_path, width, height, perfect=True, algorithm=algorithm
    )
    maze = maze_analyzer.Maze.from_file(str(path))
    report = maze_analyzer.analyze(maze)

    assert report.incoherent == ()
    assert report.disconnected_corridors == 0
    assert report.exit_reachable is True
    assert report.loops == 0
    assert report.unreachable_key_cells == ()
    assert maze_analyzer.verdict(report, 2, 0).startswith("PERFECT maze:")


@pytest.mark.parametrize("algorithm", ALGORITHMS)
@pytest.mark.parametrize(("width", "height"), [(12, 9), (15, 15), (20, 15)])
def test_analyzer_imperfect_bonus_grade_mazes(
    tmp_path: Path, algorithm: str, width: int, height: int
) -> None:
    """Verify imperfect mazes are braided with zero real dead-ends."""
    path = _export_generated(
        tmp_path, width, height, perfect=False, algorithm=algorithm
    )
    maze = maze_analyzer.Maze.from_file(str(path))
    report = maze_analyzer.analyze(maze)

    assert report.incoherent == ()
    assert report.disconnected_corridors == 0
    assert report.exit_reachable is True
    assert report.loops >= 2
    assert report.dead_ends[0] == 0
    assert report.unreachable_key_cells == ()

    result = maze_analyzer.verdict(report, 2, 0)
    assert result.startswith("Pac-Man-USABLE:")
    assert "bonus-grade (perfectly braided)" in result


@pytest.mark.parametrize("algorithm", ALGORITHMS)
@pytest.mark.parametrize("perfect", [True, False])
def test_analyzer_cli_entrypoint(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    algorithm: str,
    perfect: bool,
) -> None:
    """Verify maze_analyzer.main() CLI output for perfect and braided."""
    path = _export_generated(
        tmp_path, 20, 15, perfect=perfect, algorithm=algorithm
    )
    code = maze_analyzer.main(
        [str(path), "--min-loops", "2", "--max-dead-ends", "0"]
    )
    captured = capsys.readouterr()

    assert code == maze_analyzer.EXIT_OK
    assert "Wall coherence   : OK" in captured.out
    if perfect:
        assert "Verdict: PERFECT maze:" in captured.out
    else:
        assert "Verdict: Pac-Man-USABLE:" in captured.out
        assert "bonus-grade" in captured.out


def test_analyzer_detects_incoherent_and_missing_files(
    tmp_path: Path,
) -> None:
    """Verify maze_analyzer flags missing files and mismatched shared walls."""
    missing_code = maze_analyzer.main([str(tmp_path / "missing.txt")])
    assert missing_code == maze_analyzer.EXIT_MALFORMED

    bad_path = tmp_path / "incoherent.txt"
    bad_path.write_text("DF\n\n0,0\n1,0\nE\n", encoding="utf-8")
    maze = maze_analyzer.Maze.from_file(str(bad_path))
    report = maze_analyzer.analyze(maze)

    assert len(report.incoherent) == 2
    assert maze_analyzer.verdict(report, 2, 0).startswith("INCOHERENT walls:")

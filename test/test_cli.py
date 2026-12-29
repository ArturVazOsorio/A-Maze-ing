"""End-to-end CLI integration and edge-case tests for a_maze_ing.py."""

from pathlib import Path

import pytest

from a_maze_ing import main


def _write_config(
    tmp_path: Path,
    width: int = 8,
    height: int = 6,
    entry: str = "0,0",
    exit_pos: str = "7,5",
    perfect: str = "True",
    seed: str = "42",
    output_file: str | None = None,
) -> tuple[Path, Path]:
    """Create a temporary config.txt and return (config_path, output_path)."""
    out_path = (
        Path(output_file) if output_file is not None else tmp_path / "maze.txt"
    )
    cfg_path = tmp_path / "config.txt"
    cfg_path.write_text(
        f"WIDTH={width}\n"
        f"HEIGHT={height}\n"
        f"ENTRY={entry}\n"
        f"EXIT={exit_pos}\n"
        f"OUTPUT_FILE={out_path}\n"
        f"PERFECT={perfect}\n"
        f"SEED={seed}\n",
        encoding="utf-8",
    )
    return (cfg_path, out_path)


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["a_maze_ing.py"],
        ["a_maze_ing.py", "config.txt", "extra.txt"],
    ],
)
def test_cli_invalid_argv(
    argv: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    """Verify missing or extra CLI arguments return 1 with an error message."""
    code = main(argv)
    captured = capsys.readouterr()
    assert code == 1
    assert "Error:" in captured.err


def test_cli_missing_config_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Verify non-existent config file returns 1 without traceback."""
    code = main(["a_maze_ing.py", str(tmp_path / "missing.txt")])
    captured = capsys.readouterr()
    assert code == 1
    assert "Error:" in captured.err


@pytest.mark.parametrize(
    "bad_content",
    [
        "WIDTH=10\nHEIGHT=10\n",
        "WIDTH 10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
        "OUTPUT_FILE=m.txt\nPERFECT=True\n",
        "WIDTH=abc\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
        "OUTPUT_FILE=m.txt\nPERFECT=True\n",
        "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
        "OUTPUT_FILE=m.txt\nPERFECT=invalid\n",
        "WIDTH=10\nHEIGHT=10\nENTRY=2,2\nEXIT=2,2\n"
        "OUTPUT_FILE=m.txt\nPERFECT=True\n",
        "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
        "OUTPUT_FILE=/no_such_dir_xyz/maze.txt\nPERFECT=True\n",
        "WIDTH=101\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
        "OUTPUT_FILE=m.txt\nPERFECT=True\n",
    ],
)
def test_cli_invalid_config_and_export_errors(
    tmp_path: Path,
    bad_content: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify invalid config or unwritable output path returns 1 cleanly."""
    cfg_path = tmp_path / "bad.txt"
    cfg_path.write_text(bad_content, encoding="utf-8")

    code = main(["a_maze_ing.py", str(cfg_path)])
    captured = capsys.readouterr()
    assert code == 1
    assert "Error:" in captured.err


def test_cli_valid_interactive_flow(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify full startup, menu actions (1-7,invalid,8), and export."""
    cfg_path, out_path = _write_config(tmp_path, width=8, height=6)
    inputs = iter(["2", "3", "4", "invalid", "1", "6", "7", "8"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(inputs))

    code = main(["a_maze_ing.py", str(cfg_path)])
    assert code == 0
    assert out_path.exists()

    lines = out_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 6 + 1 + 3
    assert all(len(row) == 8 for row in lines[:6])
    assert lines[6] == ""
    assert lines[7] == "0,0"
    assert lines[8] == "7,5"
    assert len(lines[9]) > 0
    assert set(lines[9]).issubset({"N", "E", "S", "W"})


@pytest.mark.parametrize("exc_type", [EOFError, KeyboardInterrupt])
def test_cli_handles_eof_and_ctrl_c(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    exc_type: type[BaseException],
) -> None:
    """Verify EOF (Ctrl+D) and KeyboardInterrupt (Ctrl+C) exit cleanly."""
    cfg_path, _ = _write_config(tmp_path, width=5, height=5, exit_pos="4,4")

    def _raise_exc(_prompt: str = "") -> str:
        raise exc_type()

    monkeypatch.setattr("builtins.input", _raise_exc)
    assert main(["a_maze_ing.py", str(cfg_path)]) == 0


def test_cli_extreme_sizes_small_and_large(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify 2x2 (no '42' pattern notice) and 50x50 (no recursion error)."""
    monkeypatch.setattr("builtins.input", lambda _prompt="": "8")

    small_cfg, small_out = _write_config(
        tmp_path,
        width=2,
        height=2,
        entry="0,0",
        exit_pos="1,1",
        output_file=str(tmp_path / "small.txt"),
    )
    assert main(["a_maze_ing.py", str(small_cfg)]) == 0
    captured = capsys.readouterr()
    assert "42" in captured.out
    small_lines = small_out.read_text(encoding="utf-8").splitlines()
    assert len(small_lines) == 2 + 1 + 3

    large_cfg, large_out = _write_config(
        tmp_path,
        width=50,
        height=50,
        entry="0,0",
        exit_pos="49,49",
        output_file=str(tmp_path / "large.txt"),
    )
    assert main(["a_maze_ing.py", str(large_cfg)]) == 0
    large_lines = large_out.read_text(encoding="utf-8").splitlines()
    assert len(large_lines) == 50 + 1 + 3
    assert all(len(row) == 50 for row in large_lines[:50])


@pytest.mark.parametrize("algorithm", ["PRIM", "KRUSKAL"])
def test_cli_valid_algorithms(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    algorithm: str,
) -> None:
    """Verify CLI runs and exports a valid maze with PRIM and KRUSKAL."""
    out_path = tmp_path / f"{algorithm.lower()}.txt"
    cfg_path = tmp_path / f"{algorithm.lower()}.cfg"
    cfg_path.write_text(
        "WIDTH=12\nHEIGHT=10\nENTRY=0,0\nEXIT=11,9\n"
        f"OUTPUT_FILE={out_path}\nPERFECT=True\nSEED=42\n"
        f"ALGORITHM={algorithm}\n",
        encoding="utf-8",
    )
    monkeypatch.setattr("builtins.input", lambda _prompt="": "8")

    assert main(["a_maze_ing.py", str(cfg_path)]) == 0
    lines = out_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 10 + 1 + 3
    assert all(len(row) == 12 for row in lines[:10])
    assert set(lines[13]).issubset({"N", "E", "S", "W"})


def test_cli_invalid_algorithm(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify invalid ALGORITHM in config returns 1 with an error message."""
    cfg_path = tmp_path / "bad_algo.txt"
    cfg_path.write_text(
        "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=9,9\n"
        f"OUTPUT_FILE={tmp_path / 'out.txt'}\nPERFECT=True\n"
        "ALGORITHM=BOGUS\n",
        encoding="utf-8",
    )

    code = main(["a_maze_ing.py", str(cfg_path)])
    captured = capsys.readouterr()
    assert code == 1
    assert "Error:" in captured.err


def test_cli_switches_algorithms_in_menu(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify option 7 cycles DFS -> PRIM -> KRUSKAL -> DFS in the menu."""
    cfg_path, _ = _write_config(tmp_path, width=10, height=8, exit_pos="9,7")
    inputs = iter(["7", "7", "7", "8"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(inputs))

    code = main(["a_maze_ing.py", str(cfg_path)])
    captured = capsys.readouterr()
    assert code == 0
    assert "Algorithm switched to PRIM" in captured.out
    assert "Algorithm switched to KRUSKAL" in captured.out
    assert "Algorithm switched to DFS" in captured.out


def test_cli_narrow_terminal_notice(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify oversized maze still exports and prints resize notice."""
    import os

    monkeypatch.setattr(
        "app.renderer.shutil.get_terminal_size",
        lambda fallback=(80, 24): os.terminal_size((80, 24)),
    )
    monkeypatch.setattr("builtins.input", lambda _prompt="": "8")

    cfg_path, out_path = _write_config(
        tmp_path, width=30, height=10, entry="0,0", exit_pos="29,9"
    )
    code = main(["a_maze_ing.py", str(cfg_path)])
    captured = capsys.readouterr()

    assert code == 0
    assert out_path.exists()
    assert "exceeds terminal width" in captured.out


@pytest.mark.parametrize(
    ("entry", "exit_pos"),
    [
        ("1,1", "8,6"),
        ("0,0", "1,1"),
    ],
)
def test_cli_entry_or_exit_in_42_pattern_returns_error(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    entry: str,
    exit_pos: str,
) -> None:
    """Verify entry or exit overlapping the '42' pattern exits cleanly."""
    cfg_path, _ = _write_config(
        tmp_path, width=9, height=7, entry=entry, exit_pos=exit_pos
    )
    code = main(["a_maze_ing.py", str(cfg_path)])
    captured = capsys.readouterr()

    assert code == 1
    assert "Error:" in captured.err


def test_cli_output_same_as_config_returns_error(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify OUTPUT_FILE pointing to config file fails without overwrite."""
    cfg_path = tmp_path / "config.txt"
    original = (
        "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=9,9\n"
        f"OUTPUT_FILE={cfg_path}\nPERFECT=True\n"
    )
    cfg_path.write_text(original, encoding="utf-8")

    code = main(["a_maze_ing.py", str(cfg_path)])
    captured = capsys.readouterr()

    assert code == 1
    assert "Error:" in captured.err
    assert cfg_path.read_text(encoding="utf-8") == original

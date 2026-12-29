"""Unit tests for app.config parser and validation."""

from pathlib import Path

import pytest

from app.config import ConfigError, load_config


def test_load_valid_config(tmp_path: Path) -> None:
    """Verify valid config with comments, blank lines, and lowercase keys."""
    cfg_file = tmp_path / "config.txt"
    cfg_file.write_text(
        "# Comment line\n"
        "\n"
        "width=20\n"
        "HEIGHT=15\n"
        "entry=0,0\n"
        "EXIT=19,14\n"
        "output_file=maze.txt\n"
        "perfect=false\n"
        "seed=42\n",
        encoding="utf-8",
    )

    cfg = load_config(str(cfg_file))

    assert cfg.width == 20
    assert cfg.height == 15
    assert cfg.entry == (0, 0)
    assert cfg.exit_pos == (19, 14)
    assert cfg.output_file == "maze.txt"
    assert cfg.perfect is False
    assert cfg.seed == 42
    assert cfg.algorithm == "DFS"


def test_file_errors(tmp_path: Path) -> None:
    """Verify missing file, directory, and binary file raise ConfigError."""
    with pytest.raises(ConfigError):
        load_config(str(tmp_path / "file_not_found.txt"))

    with pytest.raises(ConfigError):
        load_config(str(tmp_path))

    binary_file = tmp_path / "bin.dat"
    binary_file.write_bytes(b"\x80\x81\x82\xff\xfe")
    with pytest.raises(ConfigError):
        load_config(str(binary_file))


@pytest.mark.parametrize(
    "content",
    [
        "WIDTH=10\nHEIGHT=10\n",
        (
            "WIDTH=0\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=abc\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=10\nHEIGHT=10\nENTRY=2,2\nEXIT=2,2\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=10,10\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=10\nHEIGHT=10\nENTRY=-1,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=10\nHEIGHT=10\nENTRY=0,0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=maybe\n"
        ),
        (
            "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\npotato=123\n"
        ),
        (
            "WIDTH 10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=10\nwidth=20\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\nALGORITHM=INVALID\n"
        ),
        (
            "WIDTH=101\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=10\nHEIGHT=101\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\n"
        ),
        (
            "WIDTH=1_0\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=+10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=10 # comment\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        ),
        (
            "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\nSEED=1_2\n"
        ),
    ],
)
def test_invalid_configs(tmp_path: Path, content: str) -> None:
    """Verify all invalid config contents raise ConfigError."""
    cfg_file = tmp_path / "bad_config.txt"
    cfg_file.write_text(content, encoding="utf-8")

    with pytest.raises(ConfigError):
        load_config(str(cfg_file))


@pytest.mark.parametrize(
    ("raw_algo", "expected"),
    [
        ("DFS", "DFS"),
        ("prim", "PRIM"),
        ("KRUSKAL", "KRUSKAL"),
    ],
)
def test_valid_algorithm_config(
    tmp_path: Path, raw_algo: str, expected: str
) -> None:
    """Verify valid ALGORITHM values are accepted and uppercased."""
    cfg_file = tmp_path / "algo_config.txt"
    cfg_file.write_text(
        "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=9,9\n"
        "OUTPUT_FILE=m.txt\nPERFECT=True\n"
        f"ALGORITHM={raw_algo}\n",
        encoding="utf-8",
    )

    cfg = load_config(str(cfg_file))
    assert cfg.algorithm == expected


def test_max_dimensions_accepted(tmp_path: Path) -> None:
    """Verify WIDTH=100 and HEIGHT=100 are accepted."""
    cfg_file = tmp_path / "max_config.txt"
    cfg_file.write_text(
        "WIDTH=100\nHEIGHT=100\nENTRY=0,0\nEXIT=99,99\n"
        "OUTPUT_FILE=m.txt\nPERFECT=True\n",
        encoding="utf-8",
    )

    cfg = load_config(str(cfg_file))
    assert cfg.width == 100
    assert cfg.height == 100


def test_output_file_cannot_match_config_file(tmp_path: Path) -> None:
    """Verify OUTPUT_FILE pointing to the config file raises ConfigError."""
    cfg_file = tmp_path / "config.txt"
    cfg_file.write_text(
        "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=9,9\n"
        f"OUTPUT_FILE={cfg_file}\nPERFECT=True\n",
        encoding="utf-8",
    )

    with pytest.raises(ConfigError):
        load_config(str(cfg_file))


@pytest.mark.parametrize("seed", [0, -42])
def test_seed_zero_negative_and_spaced_coords(
    tmp_path: Path, seed: int
) -> None:
    """Verify SEED=0, negative seeds, and spaces around coords parse."""
    cfg_file = tmp_path / f"cfg_{seed}.txt"
    cfg_file.write_text(
        "WIDTH=10\nHEIGHT=10\nENTRY= 0 , 0 \nEXIT= 9 , 9 \n"
        f"OUTPUT_FILE=m.txt\nPERFECT=True\nSEED={seed}\n",
        encoding="utf-8",
    )

    cfg = load_config(str(cfg_file))
    assert cfg.entry == (0, 0)
    assert cfg.exit_pos == (9, 9)
    assert cfg.seed == seed

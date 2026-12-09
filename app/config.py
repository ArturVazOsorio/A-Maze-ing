#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   config.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: aantela- <aantela-@student.42porto.com>      +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/07 16:47:53 by aantela-            #+#    #+#            #
#   Updated: 2026/12/09 21:57:48 by aantela-           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from dataclasses import dataclass


REQUIRED_KEYS: frozenset[str] = frozenset({
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
})
OPTIONAL_KEYS: frozenset[str] = frozenset({
    "SEED",
    "ALGORITHM",
})
ALLOWED_KEYS: frozenset[str] = REQUIRED_KEYS | OPTIONAL_KEYS


class ConfigError(Exception):
    """ Exception raised for error while reading or validating config.txt"""


@dataclass(frozen=True)
class MazeConfig:
    """ Validated configuration parameters for maze generation and export"""

    width: int
    height: int
    entry: tuple[int, int]
    exit_pos: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None
    algorithm: str = "DFS"


def _read_raw_keys(file_path: str) -> dict[str, str]:
    """ Read and validate KEY=VALUE pairs from a configuration file.

    Args:
        file_path: Path to the configuration file.

    Return:
        Dictionary mapping raw configuration keys to their string values.

    Raise:
        ConfigError: If the file cannot be read or has invalid syntax.
    """
    raw_config: dict[str, str] = {}

    try:
        with open(file_path, mode="r", encoding="utf-8") as file:
            for line_num, raw_line in enumerate(file, start=1):
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue

                if "=" not in line:
                    raise ConfigError(
                        f"Line {line_num}: expected 'KEY=VALUE', got '{line}'."
                        )

                key_part, value_part = line.split("=", 1)
                key = key_part.strip()
                value = value_part.strip()

                if not key or not value:
                    raise ConfigError(
                        f"Line {line_num}: key and value cannot be empty."
                    )

                if key not in ALLOWED_KEYS:
                    raise ConfigError(
                        f"Line {line_num}: unknown configuration key '{key}'."
                    )

                if key in raw_config:
                    raise ConfigError(
                        f"Line {line_num}: "
                        f"duplicate configuration key '{key}'."
                    )

                raw_config[key] = value

    except OSError as exc:
        raise ConfigError(
            f"Cannot open configuration file '{file_path}': {exc}"
        ) from exc
    except UnicodeDecodeError as exc:
        raise ConfigError(
            f"Configuration file '{file_path}' is not valid UTF-8 text."
        ) from exc

    missing = REQUIRED_KEYS - raw_config.keys()
    if missing:
        missing_list = ", ".join(sorted(missing))
        raise ConfigError(f"Missing required key: {missing_list}.")

    return raw_config


def _parse_int(raw: str, key: str) -> int:
    """ Convert a raw string value into a integer.

    Args:
        raw: Raw string read from configuration file.
        key: Name of the configuration key for error messages.

    Returns:
        Parsed integer value

    Raise:
        ConfigError: If the string in not a valid integer.
    """
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigError(
            f"Invalid integer for '{key}':'{raw}'."
            ) from exc


def _parse_positive_int(raw: str, key: str) -> int:
    """ Convert a raw string value into a strictly positive integer (> 0).

    Args:
        raw: Raw string read from configuration file.
        key: Name of the configuration key (normally for error).

    Returns:
        Parsed positive integer.

    Raises:
        ConfigError: If the value in not an integer or is <= 0.
"""
    value = _parse_int(raw, key)
    if value <= 0:
        raise ConfigError(f"'{key}' must be greater tha 0, got {value}.")
    return value


def _parse_coord(raw: str, key: str) -> tuple[int, int]:
    """ Parse an 'x,y' string into a 2-tuple of integers.

    Args:
        raw: Raw coordinate string in 'x,y' format.
        key: Name of configuration key ('ENTRY' or 'EXIT').

    Returns:
        Tuple (x, y) of integer coordinates.

    Raises:
        ConfigError: If the coordinate does not follow,
        'x,y' with two positive integer include '0'
    """
    parts = raw.split(",")
    if len(parts) != 2:
        raise ConfigError(
            f"Invalid coordinate format for '{key}': expected 'x, y', "
            f"got '{raw}'."
        )
    x_coord = _parse_int(parts[0].strip(), f"{key}.x")
    y_coord = _parse_int(parts[1].strip(), f"{key}.y")
    if x_coord < 0 or y_coord < 0:
        raise ConfigError(
            f"Coordinates for '{key}' cannot be negative, "
            f"got ({x_coord}, {y_coord})."
            )
    return (x_coord, y_coord)


def _parse_bool(raw: str, key: str) -> bool:
    """Parse a boolean string ('True' or 'False', case-insensitive).

    Args:
        raw: str Raw boolean string.
        key: str Name of the configuration key.

    Returns:
        True or False.

    Raises:
        ConfigError: If the value is neither 'true' nor 'false'.
    """
    normalized = raw.lower()
    if normalized == "true":
        return True
    if normalized == "false":
        return False
    raise ConfigError(
        f"Invalid boolean for '{key}': expected 'True' or 'False', "
        f"got '{raw}'."
    )


def load_config(file_path: str) -> MazeConfig:
    """ Load , parse and validate a maze configuration file.

    Args:
        file_path (str): Path to the configuration file (ex: 'config.txt')

    Returns:
        MazeConfig: A fully validated MazeConfig instance

    Raises:
        ConfigError: If any file, syntax, type or boundary check fails.
    """
    raw = _read_raw_keys(file_path)

    width = _parse_positive_int(raw["WIDTH"], "WIDTH")
    height = _parse_positive_int(raw["HEIGHT"], "HEIGHT")
    entry = _parse_coord(raw["ENTRY"], "ENTRY")
    exit_pos = _parse_coord(raw["EXIT"], "EXIT")
    perfect = _parse_bool(raw["PERFECT"], "PERFECT")
    output_file = raw["OUTPUT_FILE"]

    seed: int | None = None
    if "SEED" in raw:
        seed = _parse_int(raw["SEED"], "SEED")

    algorithm = raw.get("ALGORITHM", "DFS").upper()

    entry_x, entry_y = entry
    if not (0 <= entry_x < width and 0 <= entry_y < height):
        raise ConfigError(
            f"ENTRY {entry} is out of bounds for grid {width}x{height}."
        )

    exit_x, exit_y = exit_pos
    if not (0 <= exit_x < width and 0 <= exit_y < height):
        raise ConfigError(
            f"EXIT {exit_pos} is out of bounds for grid {width}x{height}."
        )

    if entry == exit_pos:
        raise ConfigError(
            f"ENTRY and EXIT cannot be the same "
            f"coordinates {entry}x{exit_pos}."
        )
    return MazeConfig(
        width=width,
        height=height,
        entry=entry,
        exit_pos=exit_pos,
        output_file=output_file,
        perfect=perfect,
        seed=seed,
        algorithm=algorithm,
    )


if __name__ == "__main__":
    import sys
    import tempfile
    target_paths: tuple[str, ...] = (
        "config.txt",
        "file_not_found.txt",
        "app",
        "/bin/ls",
    )

    for target_path in target_paths:
        print(f"--- Testing: {target_path} ---")
        try:
            parsed_config = load_config(target_path)
            print(f"Success! Configuration loaded:\n{parsed_config}\n")
        except ConfigError as err:
            print(f"Error in configuration: {err}\n", file=sys.stderr)
    invalid_cases: list[tuple[str, str]] = [
        ("Missing key", "WIDTH=10\nHEIGHT=10\n"),
        (
            "WIDTH zero",
            "WIDTH=0\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n",
        ),
        (
            "ENTRY == EXIT",
            "WIDTH=10\nHEIGHT=10\nENTRY=2,2\nEXIT=2,2\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n",
        ),
        (
            "EXIT out of bound",
            "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=10,10\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n",
        ),
        (
            "Negative coord",
            "WIDTH=10\nHEIGHT=10\nENTRY=-1,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\n",
        ),
        (
            "Invalid PERFECT",
            "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=maybe\n",
        ),
        (
            "Unknown key",
            "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=5,5\n"
            "OUTPUT_FILE=m.txt\nPERFECT=True\npotato=123\n",
        ),
    ]

    for label, content in invalid_cases:
        print(f"--- Testing case: {label} ---")
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".txt"
        ) as tmp:
            tmp.write(content)
            tmp.flush()
            try:
                parsed_config = load_config(tmp.name)
                print(f"Unexpected success: {parsed_config}\n")
            except ConfigError as err:
                print(f"Error in configuration: {err}\n", file=sys.stderr)

#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   config.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: aantela- <aantela-@student.42porto.com>      +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/07 16:47:53 by aantela-            #+#    #+#            #
#   Updated: 2026/12/08 17:48:21 by aantela-           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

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
ALLOWED_KEYS: frozenset[str] = REQUIRED_KEYS |  OPTIONAL_KEYS

class ConfigError(Exception):
    """ Exception raised for error while reading or validating config.txt"""
    
def validator_input(file_path: str) -> dict[str, str]:
    """" Read KEY=VALUE pairs from a configuration file.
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
            for line_num , raw_line in enumerate(file, start=1):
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
                        f"Line {line_num}: unknown configuratio key '{key}'."
                    )
                
                if key in raw_config:
                    raise ConfigError(
                        f"Line {line_num}: duplicate configuration key 'key'."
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
#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   config.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: aantela- <aantela-@student.42porto.com>      +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/12/07 16:47:53 by aantela-            #+#    #+#            #
#   Updated: 2026/12/07 17:24:24 by aantela-           ###   ########.fr      #
#                                                                             #
# ########################################################################### #

from pydantic import BaseModel, Field
from dataclasses import dataclass

@dataclass
class config_maze(BaseModel):
    WIDTH: int = Field(ge=1)
    HEIGHT: int = Field(ge=1)
    ENTRY: tuple[int, int] = Field(ge=1)
    EXIT: tuple[int, int] = Field(ge=1)
    
def validator_input(filename: str) -> list:
    with open(filename, encoding="utf-8") as file:
        data = file.read()
        for line in data:
            if line.startswith("#"):
                continue
            else:
                
    return (config)
import re
from shutil import get_terminal_size

from blasmodcli.model import Mod
from blasmodcli.utils import Color
from blasmodcli.utils.resolver import ModTag
from blasmodcli.utils.message import Message
from blasmodcli.view.formatter import format_mod_name

ESCAPE_SEQUENCE_REGEX = re.compile(r"(\033\[([0-9]+(;[0-9]+)?)m)")
OFFSET = 8


def escaped_length(string: str) -> int:
    return len(ESCAPE_SEQUENCE_REGEX.sub("", string))


class ModList:

    def __init__(self, message: str):
        self.message = message
        self.strings: list[str] = []
        self.number_of_strings = 0
        self.minimum_column_width = 0

    def add_mod(self, mod: Mod, tag: str | None = None):
        tag = tag if tag is not None else mod.latest_tag
        self.add_string(f"{format_mod_name(mod)}-{Color.YELLOW.fmt(tag)}")

    def add_mods(self, mod_tags: list[ModTag]):
        for mod, tag in mod_tags:
            self.add_mod(mod, tag)

    def add_string(self, string: str):
        length = escaped_length(string)
        self.strings.append(string)
        if length > self.minimum_column_width:
            self.minimum_column_width = length
        self.number_of_strings += 1

    @property
    def number_of_columns(self) -> int:
        return self.total_width // self.minimum_column_width

    @property
    def total_width(self) -> int:
        return get_terminal_size().columns - OFFSET

    def display(self):
        Message.info(self.message)
        column = 0
        for string in self.strings:
            if column == self.number_of_columns:
                print()
                column = 0

            if column == 0:
                print(" " * OFFSET, end="")
            else:
                print(end=" ")
            padding = self.minimum_column_width - escaped_length(string)
            print(string, end=" " * padding)
            column += 1
        print()

    def sort(self):
        self.strings.sort()

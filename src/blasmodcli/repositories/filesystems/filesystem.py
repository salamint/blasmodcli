from collections.abc import Sequence, Generator
from pathlib import Path
from re import Match

from blasmodcli.model import Game, Mod, ModTag
from blasmodcli.repositories.filesystems.entry import Entry, FILENAME_PATTERN
from blasmodcli.repositories.repository import IRepository
from blasmodcli.utils import Directories


class FileSystemRepository(IRepository[Path]):

    def __init__(
            self,
            directory: Path,
            default_extension: str,
            accepted_extensions: Sequence[str] | None = None
    ):
        self.directory = Directories.require(directory)
        self.default_extension = default_extension
        self.accepted_extensions = accepted_extensions if accepted_extensions is not None else (self.default_extension,)

    def get_all(self) -> list[Path]:
        files = []
        for entry in self.directory.iterdir():
            if not entry.is_file():
                continue
            files.append(entry)
        return files

    def get_all_entries(self) -> 'Generator[Entry, None, None]':
        for file in self.get_all():
            entry = self.entry(file)
            if entry is not None:
                yield entry

    def get_all_tags(self, game: Game) -> list[ModTag]:
        mod_tags = []
        for mod in game.mods:
            tags = self.get_all_tags_of(mod)
            for tag in tags:
                mod_tags.append(ModTag(mod, tag))
        return mod_tags

    def get_all_latest_tags(self, game: Game) -> list[ModTag]:
        mod_tags = []
        for mod in game.mods:
            tag = self.get_latest_tag(mod)
            if tag is None:
                continue
            mod_tags.append(ModTag(mod, tag))
        return mod_tags

    def get_all_tags_of(self, mod: Mod) -> list[str]:
        tags: list[str] = []
        for entry in self.get_entries_for(mod):
            tags.append(entry.tag)
        return tags

    def get_entries_for(self, mod: Mod, tag: str | None = None) -> 'Generator[Entry, None, None]':
        for file in self.get_files_for(mod, tag):
            entry = self.entry(file)
            if entry is not None:
                yield entry

    def get_entry_for(self, mod_tag: ModTag) -> Entry | None:
        file = self.get_file_for(mod_tag)
        if file is None:
            return None
        return self.entry(file)

    def get_files_for(self, mod: Mod, tag: str | None = None) -> 'Generator[Path, None, None]':
        for file in self.directory.glob(self.filename(mod, tag)):
            if file.is_file():
                yield file

    def get_file_for(self, mod_tag: ModTag) -> Path | None:
        for file in self.get_files_for(mod_tag.mod, mod_tag.name):
            return file
        return None

    def get_latest_tag(self, mod: Mod) -> str | None:
        tags = self.get_all_tags_of(mod)
        latest = None
        for tag in tags:
            if latest is None or tag > latest:
                latest = tag
        return latest

    def entry(self, file: Path) -> Entry | None:
        match = self.match(file)
        if match is None:
            return None
        return Entry(
            match.group("game_id"),
            match.group("source_name"),
            match.group("mod_name"),
            match.group("version"),
            match.group("ext")
        )

    def file(self, mod_tag: ModTag) -> Path:
        return self.directory / self.filename(mod_tag.mod, mod_tag.name)

    def filename(self, mod: Mod, tag: str | None = None) -> str:
        """
        Returns the name of the archive file for a mod.
        If no tag is specified, used a wildcard to represent archives for every tag of a mod.
        :param mod: The mod from which the archive name is created.
        :param tag: The tag of the archive, defaults to None (*).
        :return: The name of the archive with its .zip suffix.
        """
        tag = tag if tag is not None else "*"
        return f"{mod.game_id}_{mod.source_name}_{mod.name}_{tag}.{self.default_extension}"

    def has(self, mod: Mod, tag: str | None = None):
        for _ in self.get_files_for(mod, tag):
            return True
        return False

    def match(self, file: Path) -> Match | None:
        match = FILENAME_PATTERN.match(file.name)
        if match is None:
            return None
        if match.group("ext") not in self.accepted_extensions:
            return None
        return match

from pathlib import Path

from blasmodcli.model import Game, Installation, ModTag, Mod
from blasmodcli.repositories.filesystems.filesystem import FileSystemRepository


class InstallationRepository(FileSystemRepository):

    def __init__(self, directory: Path):
        super().__init__(directory, "txt")

    def get(self, mod_tag: ModTag) -> Installation | None:
        entry = self.get_file_for(mod_tag)
        if entry is None:
            return None
        return Installation(entry, mod_tag)

    def get_upgrades(self, game: Game) -> list[ModTag]:
        upgrades = []
        for mod, tag in self.get_all_latest_tags(game):
            if tag < mod.latest_tag: # TODO: tag
                upgrades.append(ModTag(mod, tag))
        return upgrades

    def new(self, mod_tag: ModTag) -> Installation:
        installation = Installation(self.file(mod_tag), mod_tag)
        return installation

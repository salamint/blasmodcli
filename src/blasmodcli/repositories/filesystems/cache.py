from pathlib import Path

from blasmodcli.model import Mod, ModTag

from blasmodcli.repositories.filesystems.filesystem import FileSystemRepository


class CacheRepository(FileSystemRepository):

    def __init__(self, directory: Path):
        super().__init__(directory, "zip")

    def remove_all_tags(self, mod: Mod):
        for archive in self.get_files_for(mod):
            archive.unlink()

    def remove_tag(self, mod_tag: ModTag):
        self.file(mod_tag).unlink()

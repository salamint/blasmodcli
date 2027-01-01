from .cache import CacheRepository
from .filesystem import FileSystemRepository
from .installations import InstallationRepository

from blasmodcli.config.filesystem import AppDirs


class FileSystemRepositories:

    def __init__(self, dirs: AppDirs):
        self.cache = CacheRepository(dirs.cache / "mods")
        self.installations = InstallationRepository(dirs.data / "installations")

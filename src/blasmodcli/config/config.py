from pathlib import Path

from blasmodcli.config.directories import GamesConfigurationDirectory, SourcesConfigurationDirectory
from blasmodcli.config.env import Env
from blasmodcli.config.filesystem import AppDirs, mkdir
from blasmodcli.repositories import TableRepositories


class Configuration:

    def __init__(self, app_name: str, directory: Path | None = None):
        self.dirs = AppDirs(app_name)
        self.directory = mkdir(directory if directory is not None else Env.CONFIG_DIR.get_dir(self.dirs.config))
        self.file = self.directory / "general.toml"
        self.games = GamesConfigurationDirectory(self.directory / "games")
        self.sources = SourcesConfigurationDirectory(self.directory / "sources")

    def load(self, tables: TableRepositories):
        self.games.load_all(tables.games)
        self.sources.load_all(tables.sources)

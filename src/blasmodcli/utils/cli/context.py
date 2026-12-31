from sqlalchemy import Engine

from blasmodcli.repositories import FileSystemRepositories, TableRepositories
from blasmodcli.config import Configuration


class CommandContext:

    def __init__(self, config: Configuration, engine: Engine):
        self.config = config
        self.fs = FileSystemRepositories(self.config.dirs)
        self.tables = TableRepositories(engine)

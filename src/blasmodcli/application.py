from logging import FileHandler, StreamHandler, Formatter, DEBUG, WARNING
import sys

from sqlalchemy import create_engine

from blasmodcli.config import Configuration
from blasmodcli.model import Base
from blasmodcli.utils import logger
from blasmodcli.repositories import FileSystemRepositories, TableRepositories
from blasmodcli.utils.message import MessageFormatter


class BlasmodApplication:

    def __init__(self, configuration: Configuration):
        self.config = configuration
        self.init_logger()
        database_file = self.config.dirs.data / "database.sqlite3"
        self.engine = create_engine(f"sqlite:///{database_file.absolute()}")
        self.fs = FileSystemRepositories(self.config.dirs)
        self.tables = TableRepositories(self.engine)

        # Initializing the database and updating the games first
        Base.metadata.create_all(self.engine)
        self.config.games.load_all(self.tables.games)

    def init_logger(self):
        file_formatter = Formatter("[%(asctime)s][%(levelname)s][%(name)s]: %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
        file_handler = FileHandler(self.config.dirs.state / "main.log")
        file_handler.setLevel(DEBUG)
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

        stream_formatter = MessageFormatter()
        stream_handler = StreamHandler(sys.stdout)
        stream_handler.setLevel(WARNING)
        stream_handler.setFormatter(stream_formatter)
        logger.addHandler(stream_handler)

        logger.setLevel(DEBUG)
        logger.info("============================ [ NEW SESSION ] ============================")

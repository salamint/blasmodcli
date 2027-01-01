from abc import abstractmethod, ABC
from pathlib import Path
from tomllib import TOMLDecodeError
from typing import Any, Generic, TypeVar, Generator
import tomllib

from blasmodcli.config.filesystem import mkdir
from blasmodcli.exceptions.utils import ConfigurationException, MissingFieldException, MissingSectionException, InvalidFieldTypeException
from blasmodcli.repositories.tables.table import TableRepository
from blasmodcli.utils.message import logger

T = TypeVar("T")


class ConfigurationDirectory(ABC, Generic[T]):

    def __init__(self, directory: Path):
        self.directory = mkdir(directory)
        self.all: list[T] = []

    def config_files(self, repository: type[TableRepository]) -> 'Generator[ConfigurationFile[T], None, None]':
        for file in self.files():
            yield self.make_config_file(file, repository)

    def files(self) -> 'Generator[Path, None, None]':
        for entry in self.directory.rglob("*.toml"):
            if entry.is_file():
                yield entry

    @abstractmethod
    def make_config_file(self, file: Path, repository: type[TableRepository]) -> 'ConfigurationFile[T]':
        pass

    def load_config_file(self, config_file: ConfigurationFile[T]) -> int:
        try:
            instances = config_file.load()
            self.all.extend(instances)
            return len(instances)
        except (ConfigurationException, TOMLDecodeError) as e:
            logger.error(e)
            return 0

    def load_all(self, repository: type[TableRepository]):
        for config_file in self.config_files(repository):
            self.load_config_file(config_file)

    def load_file(self, file: Path, repository: type[TableRepository]) -> int:
        config_file = self.make_config_file(file, repository)
        return self.load_config_file(config_file)


class ConfigurationFile(ABC, Generic[T]):

    def __init__(self, file: Path):
        self.file = file
        self.data = {}

    def load(self) -> list[T]:
        with self.file.open("rb") as file:
            self.data = tomllib.load(file)
            return self.parse()

    @abstractmethod
    def parse(self) -> list[T]:
        pass


class ConfigurationFileSection:

    def __init__(self, file: Path, name: str, data: dict[str, Any]):
        self.file = file
        self.name = name
        self.data = data

    def get(self, field_name: str, expected_type: type) -> Any:
        try:
            value = self.data[field_name]
            if not isinstance(value, expected_type):
                raise InvalidFieldTypeException(self.file, self.name, field_name, expected_type, type(value))
            return value
        except KeyError:
            raise MissingFieldException(self.file, self.name, field_name)

    def get_subsection(self, key: str) -> 'ConfigurationFileSection':
        name = f"{self.name}.{key}"
        try:
            return ConfigurationFileSection(self.file, name, self.data[key])
        except KeyError:
            raise MissingSectionException(self.file, name)

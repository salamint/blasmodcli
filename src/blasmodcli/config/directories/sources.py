from pathlib import Path

from blasmodcli.config.directories.directory import ConfigurationDirectory, ConfigurationFile, ConfigurationFileSection
from blasmodcli.model import Source
from blasmodcli.repositories import SourceRepository
from blasmodcli.repositories.tables.table import TableRepository


class SourcesConfigurationDirectory(ConfigurationDirectory[Source]):

    def make_config_file(self, file: Path, repository: type[TableRepository]) -> 'ConfigurationFile[Source]':
        return SourceConfigurationFile(file, repository)


class SourceConfigurationFile(ConfigurationFile[Source]):

    def __init__(self, file: Path, repository: SourceRepository):
        super().__init__(file)
        self.repository = repository

    def parse(self) -> list[Source]:
        sources = []
        for source_name, games in self.data.items():
            for game_id, attrs in games.items():
                section = ConfigurationFileSection(self.file, f"{source_name}.{game_id}", attrs)
                source = Source(
                    game_id=game_id,
                    name=source_name,
                    format=section.get("format", str),
                    url=section.get("url", str),
                    maintainer=section.get("maintainer", str),
                )
                sources.append(source)
        return sources

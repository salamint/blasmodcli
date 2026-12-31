from pathlib import Path

from blasmodcli.config.directories.directory import ConfigurationDirectory, ConfigurationFile, ConfigurationFileSection
from blasmodcli.model import Game, ModdingTools, ModdingToolsDependency
from blasmodcli.repositories import GameRepository
from blasmodcli.repositories.tables.table import TableRepository

MODDING_TOOLS_SECTION_NAME = "tools"


def load_modding_tools(parent_section: ConfigurationFileSection) -> ModdingTools:
    section = parent_section.get_subsection(MODDING_TOOLS_SECTION_NAME)
    modding_tools = ModdingTools(
        mod_loader=section.get("mod_loader", str),
        format=section.get("format", str),
        url=section.get("url", str),
        author=section.get("author", str),
        script_filename=section.data.get("script_filename"),
    )
    dependencies = section.data.pop("dependencies", {})
    for name, display_name in dependencies.items():
        ModdingToolsDependency(modding_tools=modding_tools, name=name, display_name=display_name)
    return modding_tools


class GamesConfigurationDirectory(ConfigurationDirectory[Game]):

    def __init__(self, directory: Path):
        super().__init__(directory)
        self.games: dict[str, Game] = {}

    def make_config_file(self, file: Path, repository: type[TableRepository]) -> 'ConfigurationFile[Game]':
        return GameConfigurationFile(file, repository)


class GameConfigurationFile(ConfigurationFile[Game]):

    def __init__(self, file: Path, repository: GameRepository):
        super().__init__(file)
        self.repository = repository

    def parse(self) -> list[Game]:
        games = []
        for section_name, data in self.data.items():
            section = ConfigurationFileSection(self.file, section_name, data)
            game = Game(
                id=section_name,
                title=section.get("title", str),
                steamapp_id=section.get("steamapp_id", int),
                developer=section.get("developer", str),
                publisher=section.get("publisher", str),
                linux_native=section.get("linux_native", bool),
                saves_directory=section.get("saves_directory", str),
                modding_tools=load_modding_tools(section)
            )
            game = self.repository.update(game)
            #self.games[section_name] = game
            games.append(game)
        return games

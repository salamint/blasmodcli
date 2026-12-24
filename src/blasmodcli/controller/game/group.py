from abc import ABC

from blasmodcli.model import ModState, ModTag
from blasmodcli.utils import logger
from blasmodcli.utils.cli import CommandHandler


class GameCommandGroup(CommandHandler, ABC):
    """ Regroups commands that operate on a single mod. """
    __group__ = "game"

    def get_mods(self, state: ModState = ModState.NONE) -> list[ModTag]:
        precision = f" that are {state.name.lower()}" if state is not ModState.NONE else ""
        logger.debug(f"Querying all mods for {self.game.title}{precision}...")
        mod_tags = []
        match state:
            case ModState.NONE:
                for mod in self.game.mods:
                    mod_tags.append(ModTag(mod))
            case ModState.CACHED:
                for mod_tag in self.fs.cache.get_all_latest_tags(self.game):
                    mod_tags.append(mod_tag)
            case ModState.INSTALLED:
                for mod_tag in self.fs.installations.get_all_latest_tags(self.game):
                    mod_tags.append(mod_tag)
        return mod_tags

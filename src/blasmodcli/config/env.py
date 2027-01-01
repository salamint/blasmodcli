from enum import StrEnum
from pathlib import Path
import os

from blasmodcli.utils.message import logger

ENVVAR_PREFIX = "BLASMOD_"


class Env(StrEnum):
    """ Stores the environment variables' names and provides helper functions to fetch their values. """
    # XDG home directories
    XDG_CACHE_HOME = "XDG_CACHE_HOME"
    XDG_CONFIG_HOME = "XDG_CONFIG_HOME"
    XDG_DATA_HOME = "XDG_DATA_HOME"
    XDG_STATE_HOME = "XDG_STATE_HOME"

    # App related environment variables
    CACHE_DIR = ENVVAR_PREFIX + "CACHE_DIR"
    CONFIG_DIR = ENVVAR_PREFIX + "CONFIG_DIR"
    DATA_DIR = ENVVAR_PREFIX + "DATA_DIR"
    STATE_DIR = ENVVAR_PREFIX + "STATE_DIR"
    TEMP_DIR = ENVVAR_PREFIX + "TEMP_DIR"

    # Steam related environment variables
    STEAM_DATA_HOME = "STEAM_DATA_HOME"

    def get(self, default: str | None = None) -> str | None:
        """
        Retrieves the value of an environment variable.
        :param default: The default value to return if the variable is unset (defaults to None).
        :return: The value of the variable if it is set, or the default value passed, or None.
        """
        return os.getenv(self.value, default)

    def is_set(self) -> bool:
        """
        Checks if the environment variable is set or not.
        :return: True if it is set False otherwise.
        """
        return self.value in os.environ

    def get_dir(self, default: Path, make: bool = True) -> Path:
        env = self.get()
        if env is None:
            directory = default
        else:
            directory = Path(env)

        if make:
            directory.mkdir(parents=True, exist_ok=True)
        elif not directory.is_dir():
            logger.warning(
                f"The directory '{directory}' specified by the '{self.value}' environment variable does not exist, "
                f"using the default '{default}' directory instead."
            )
        return directory

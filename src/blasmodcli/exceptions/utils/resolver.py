from blasmodcli.exceptions.base import ApplicationException
from blasmodcli.model import Mod


class DependencyResolutionException(ApplicationException):
    pass


class UnresolvableDependency(DependencyResolutionException):

    def __init__(self, mod: Mod, minimum_tag: str, maximum_tag: str):
        self.mod = mod
        self.minimum_tag = minimum_tag
        self.maximum_tag = maximum_tag

    def __str__(self) -> str:
        return (f"{self.mod.display_name}'s minimum and maximum versions required are {self.minimum_tag}"
                f" and {self.maximum_tag} respectively ({self.minimum_tag} > {self.maximum_tag}).")

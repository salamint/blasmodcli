from blasmodcli.model import Mod, ModState, ModTag
from blasmodcli.repositories import FileSystemRepositories

from blasmodcli.utils.colors import Color
from blasmodcli.view.table import Table


SEPARATOR = ", "


class DateFormat:
    SIMPLE = "%Y-%m-%d"
    DETAILED = "%A, %e %B %Y"


def format_bool(boolean: bool) -> str:
    if boolean:
        return Color.GREEN.fmt("Yes")
    return Color.RED.fmt("No")


def format_mod_name(mod: Mod, display_name: bool = True) -> str:
    color = Color.BLUE if mod.is_library else Color.WHITE
    return color.fmt(mod.display_name if display_name else mod.name)


def format_mod_authors_list(mod: Mod) -> str:
    return SEPARATOR.join(author.name for author in mod.authors)


def format_mod_dependencies_list(mod: Mod) -> str:
    return SEPARATOR.join(dep.dependency.name for dep in mod.dependencies)


class Formatter:

    def __init__(self, fs: FileSystemRepositories, focus: ModState = ModState.NONE):
        self.fs = fs
        self.focus = focus

    def get_tag(self, mod_tag: ModTag) -> str:
        match self.focus:
            case ModState.NONE:
                return str(mod_tag.name)
            case ModState.CACHED:
                cached_tag = self.fs.cache.get_latest_tag(mod_tag.mod)
                if cached_tag is None:
                    return "unknown"
                return str(cached_tag)
            case ModState.INSTALLED:
                installation = self.fs.installations.get(mod_tag)
                if installation is None:
                    return "unknown"
                return str(installation.tag)

    def get_badge(self, mod, tag: str | None = None):
        if self.focus is not ModState.INSTALLED:
            installed_tag = self.fs.installations.get_latest_tag(mod)
            if installed_tag is not None:
                if tag is None or tag == installed_tag:
                    return f" {Color.CYAN.fmt("[installed]")}"
                return f" {Color.CYAN.fmt(f"[installed: {installed_tag}]")}"
        if self.focus is not ModState.CACHED:
            cached_tag = self.fs.cache.get_latest_tag(mod)
            if cached_tag is not None:
                if tag is None or tag == cached_tag:
                    return f" {Color.CYAN.fmt("[cached]")}"
                return f" {Color.YELLOW.fmt(f"[cached: {cached_tag}]")}"
        return ""


    def get_full_name(self, mod: Mod, tag: str | None = None) -> str:
        source = Color.MAGENTA.fmt(f"{mod.source_name}")
        name = format_mod_name(mod, display_name=False)
        tag = Color.YELLOW.fmt(self.get_tag(ModTag(mod, tag)))
        return f"{source}/{name}:{tag}"

    def get_installation(self, mod: Mod, tag: str | None = None):
        return self.fs.installations.get(ModTag(mod, tag))

    def is_cached(self, mod: Mod, tag: str | None = None) -> bool:
        return self.fs.cache.has(mod, tag)

    def summary(self, mod: Mod, tag: str | None = None):
        full_name = self.get_full_name(mod, tag)
        authors = Color.GREEN.fmt(format_mod_authors_list(mod))
        badge = self.get_badge(mod, tag)
        print(f"{full_name} by {authors}{badge}\n    {mod.description}")

    def print_info(self, mod: Mod, tag: str | None = None):
        installation = self.get_installation(mod, tag)
        is_installed = installation is not None

        table = Table(f"Displaying information about {mod.display_name} in version {tag}")
        table.add_row("Game", f"{mod.game.title} ({mod.game_id})")
        table.add_row("Source", mod.source_name)
        table.add_row("Name", format_mod_name(mod, display_name=False))
        table.add_row("Full name", self.get_full_name(mod, tag))
        table.add_separator()
        table.add_row("Display name", format_mod_name(mod))
        table.add_row("Description", mod.description)
        table.add_row("Is a library", mod.is_library, Color.YELLOW)
        table.add_row("Authors", format_mod_authors_list(mod), Color.GREEN)
        table.add_row("Repository", mod.repository, Color.BLUE)
        table.add_row("Dependencies", format_mod_dependencies_list(mod))
        table.add_row("Release date", mod.release_date.strftime(DateFormat.DETAILED))
        table.add_row("Latest version", mod.latest_tag, Color.YELLOW)
        table.add_separator()
        table.add_row("Cached", format_bool(self.is_cached(mod, tag)))
        table.add_row("Installed", format_bool(is_installed))
        if is_installed:
            table.add_row("Installed version", installation.version, Color.YELLOW)
        table.print()

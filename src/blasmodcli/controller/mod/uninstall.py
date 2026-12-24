from blasmodcli.controller.mod.group import ModCommandGroup
from blasmodcli.exceptions.controller import NothingToDoException
from blasmodcli.utils import Message, logger
from blasmodcli.utils.cli import Argument
from blasmodcli.utils.resolver import ModTag
from blasmodcli.view import step, NumberedList, accept_or_cancel


class Uninstall(ModCommandGroup):
    """ Deletes the mod and all of its files from the game's folder. """

    recursive: bool = Argument( "-r", default=False, help="Uninstall the dependencies of this mod if they are not required by any other installed mod.")
    yes: bool = Argument("-y", default=False, help="Skip the confirmation messages (download AND install).")

    def filter_uninstalled(self):
        filtered: list[ModTag] = []
        for mod, tag in self.mod_tags:
            if mod.installation is not None:
                filtered.append(ModTag(mod, tag))
        self.mod_tags = filtered

    def filter_required(self):
        filtered: list[ModTag] = []

        mods = [mod for mod, _ in self.mod_tags]

        for mod, tag in self.mod_tags:
            ignore = False
            for dep in mod.required_by:
                if dep.mod not in mods and dep.mod.is_installed:
                    logger.debug(f"Dependency {mod.display_name} ignored because required by {dep.mod.display_name} which is installed")
                    ignore = True
            if not ignore:
                filtered.append(ModTag(mod, tag))
        self.mod_tags = filtered

    @step("Installing mods...")
    def uninstall_mods(self):
        numbered_list = NumberedList(len(self.mod_tags))
        for mod, _ in self.mod_tags:
            progress = numbered_list.add_progress(f"Uninstalling {mod.display_name}...")
            mod.installation.delete()
            progress.success()

    async def handle(self) -> int:
        if self.recursive:
            exit_code = self.resolve_dependencies()
            if exit_code:
                return exit_code

        self.filter_uninstalled()
        self.filter_required()

        number_of_mods = len(self.mod_tags)

        if number_of_mods == 0:
            raise NothingToDoException("The mod and its dependencies are already installed.")

        self.print_mod_list("uninstall")
        if not self.yes:
            accept_or_cancel(f"Are you sure you want to uninstall {number_of_mods} mods?")

        self.uninstall_mods()
        Message.success(f"Successfully uninstalled {number_of_mods} mods!")
        return 0

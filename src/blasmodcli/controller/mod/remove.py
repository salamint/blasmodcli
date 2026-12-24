from blasmodcli.controller.mod.group import ModCommandGroup
from blasmodcli.exceptions.controller import NothingToDoException
from blasmodcli.utils import Message
from blasmodcli.utils.cli import Argument
from blasmodcli.view import NumberedList, step, accept_or_cancel


class Remove(ModCommandGroup):
    """ Removes a mod from the cache. """

    recursive: bool = Argument("-r", default=False, help="Remove from the cache the mods that this mod depends on as well.")
    yes: bool = Argument("-y", default=False, help="Skip the confirmation message.")

    def filter_uncached(self):
        filtered = []
        for mod, tag in self.mod_tags:
            if self.fs.cache.has(mod, tag):
                filtered.append((mod, tag))
        self.mod_tags = filtered

    @step("Removing mods...")
    def remove_mods(self):
        numbered_list = NumberedList(len(self.mod_tags))
        mods_deleted = 0
        for mod, tag in self.mod_tags:
            p = numbered_list.add_progress(f"Removing version {tag} of {mod.display_name} from the cache...")
            self.fs.cache.remove_tag(mod, tag)
            p.success()
            mods_deleted += 1

        if mods_deleted != 0:
            Message.success(f"{mods_deleted} mods have been successfully removed from the cache!")

    async def handle(self) -> int:
        if self.recursive:
            self.resolve_dependencies()

        self.filter_uncached()

        number_of_mods = len(self.mod_tags)
        if number_of_mods == 0:
            raise NothingToDoException("All the specified mods and dependencies are not present in the cache.")

        self.print_mod_list("remove")

        if not self.yes:
            accept_or_cancel(f"Are you sure you want to remove {number_of_mods} mods from the cache?")

        self.remove_mods()
        return 0

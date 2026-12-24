from blasmodcli.exceptions.utils import UnresolvableDependency
from blasmodcli.model import Mod, ModTag, Dependency


class ModTagRange:

    def __init__(self, dependency: Dependency):
        self.mod = dependency.dependency
        self.minimum_tag = dependency.minimum_tag
        self.maximum_tag = dependency.maximum_tag

    @property
    def most_recent_tag(self) -> str:
        return self.maximum_tag if self.maximum_tag is not None else self.mod.latest_tag

    def intersection(self, other: Dependency):
        if self.minimum_tag is None:
            self.minimum_tag = other.minimum_tag
        else:
            self.minimum_tag = self.minimum_tag if self.minimum_tag > other.minimum_tag else other.minimum_tag

        if self.maximum_tag is None:
            self.maximum_tag = other.maximum_tag
        else:
            self.maximum_tag = self.maximum_tag if self.maximum_tag > other.maximum_tag else other.maximum_tag

        if self.minimum_tag > self.maximum_tag:
            raise UnresolvableDependency(self.mod, self.minimum_tag, self.maximum_tag)


class DependencyResolver:

    def __init__(self, mods: list[Mod]):
        self.mods = mods
        self.ranges: dict[int, ModTagRange] = {}
        self.path = []

    def get_latest_tags(self) -> list[ModTag]:
        return [
            ModTag(tag_range.mod, tag_range.most_recent_tag)
            for tag_range in self.ranges.values()
        ]

    def resolve(self):
        queue: list[Dependency] = []
        for mod in self.mods:
            queue.extend(dep for dep in mod.dependencies)
        index = 0
        total = len(queue)
        while index < total:
            dependency = queue[index]
            for dep in dependency.dependency.dependencies:
                if dep in queue:
                    continue
                queue.append(dep)
                total += 1
            self.ranges[dependency.dependency_id] = ModTagRange(dependency)
            index += 1

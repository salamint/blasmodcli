from dataclasses import dataclass, field, InitVar
from datetime import date
from enum import IntEnum
from pathlib import Path
from typing import List

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, relationship
from sqlalchemy.orm import mapped_column

from blasmodcli.model.base import Base


class DateFormat:
    SIMPLE = "%Y-%m-%d"
    DETAILED = "%A, %e %B %Y"


class ModState(IntEnum):
    NONE = 0
    CACHED = 1
    INSTALLED = 2


class Mod(Base):
    __tablename__ = "mod"
    __table_args__ = (
        UniqueConstraint("game_id", "source_name", "name", name="unique_name_per_source_per_game"),
        UniqueConstraint("game_id", "source_name", "repository", name="unique_repository_per_source_per_game"),
        UniqueConstraint("game_id", "source_name", "plugin_file_name", name="unique_plugin_file_per_source_per_game"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    game_id: Mapped[str] = mapped_column(ForeignKey("game.id"))
    game: Mapped['Game'] = relationship("Game", back_populates="mods")

    source_name: Mapped[str] = mapped_column(ForeignKey("source.name"))
    source: Mapped['Source'] = relationship("Source", back_populates="mods")

    name: Mapped[str]
    display_name: Mapped[str]
    description: Mapped[str]
    is_library: Mapped[bool]
    release_date: Mapped[date]
    repository: Mapped[str]
    latest_tag: Mapped[str]
    plugin_file_name: Mapped[str]
    artifact_name: Mapped[str]

    dependencies: Mapped[List['Dependency']] = relationship(
        "Dependency",
        back_populates="mod",
        foreign_keys="Dependency.mod_id",
        cascade="all, delete-orphan"
    )

    required_by: Mapped[List['Dependency']] = relationship(
        "Dependency",
        back_populates="dependency",
        foreign_keys="Dependency.dependency_id",
        cascade="all, delete-orphan"
    )

    authors: Mapped[List['Authorship']] = relationship("Authorship", back_populates="mod")

    @property
    def full_name(self):
        return f"{self.source.name}/{self.name}"

    @property
    def plugin_file(self) -> Path:
        return self.game.plugins_directory / self.plugin_file_name


@dataclass
class ModTag:
    mod: Mod
    t: InitVar[str | None] = None
    name: str = field(init=False)

    def __post_init__(self, t: str | None):
        if t is None:
            self.name = self.mod.latest_tag
        else:
            self.name = t

    def __getitem__(self, index: int) -> Mod | str:
        if index == 0:
            return self.mod
        elif index == 1:
            return self.name
        raise IndexError

    def __str__(self) -> str:
        return f"{self.mod.name}:{self.name}"

    def get_download_url(self) -> str:
        return f"{self.mod.repository}/releases/download/{self.name}/{self.mod.artifact_name}"


from blasmodcli.model.authorship import Authorship
from blasmodcli.model.dependency import Dependency
from blasmodcli.model.game import Game
from blasmodcli.model.source import Source

from abc import ABC, abstractmethod
from argparse import Namespace

from blasmodcli.application import BlasmodApplication
from blasmodcli.exceptions.controller import NothingToDoException, UserCancelException
from blasmodcli.model import Game
from blasmodcli.cli.meta_handler import MetaCommandHandler
from blasmodcli.utils.message import Message, logger


class CommandHandler(ABC, metaclass=MetaCommandHandler):

    def __init__(self, app: BlasmodApplication, game: Game, namespace: Namespace):
        self.app = app
        self.config = self.app.config
        self.dirs = self.app.config.dirs
        self.fs = self.app.fs
        self.tables = self.app.tables
        self.game = game
        for name, arg in self.arguments.items():
            try:
                value = getattr(namespace, name)
            except AttributeError:
                value = arg.default
            setattr(self, name, value)
        for name, choice in self.choices.items():
            try:
                value = getattr(namespace, name)
            except AttributeError:
                value = choice.default
            setattr(self, name, value)

    def post_init(self) -> int:
        pass

    async def call(self, handler: MetaCommandHandler, **kwargs) -> int:
        namespace = Namespace(**kwargs)
        controller = handler(self.app, self.game, namespace)
        exit_code = controller.post_init()
        if exit_code:
            return exit_code
        return await controller.proper_handle()

    @abstractmethod
    async def handle(self) -> int:
        raise NotImplementedError

    async def proper_handle(self):
        try:
            exit_code = self.post_init()
            if exit_code:
                return exit_code
            return await self.handle()
        except NothingToDoException as e:
            Message.success(str(e))
            return 0
        except UserCancelException as e:
            logger.error(str(e))
            return 0
        except Exception as e:
            logger.error(f"{e.__class__.__name__}: {e}")
            raise e

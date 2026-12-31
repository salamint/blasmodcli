from argparse import ArgumentParser
from typing import Dict, Sequence

from blasmodcli.application import BlasmodApplication
from blasmodcli.model.game import Game
from blasmodcli.cli.meta_handler import MetaCommandHandler


class CommandLineInterface:

    def __init__(self, app: BlasmodApplication):
        self.app = app
        self.pre_parser = ArgumentParser()
        self.add_parser_arguments()
        self.parser = ArgumentParser()
        self.subparsers = self.parser.add_subparsers(dest="handler")
        self.handlers: 'Dict[str, MetaCommandHandler]' = {}

    def add_handler(self, handler: 'MetaCommandHandler'):
        handler.add_subparser_to(self.subparsers)
        self.handlers[handler.command] = handler

    def parse_args(self, game: 'Game', args: Sequence[str] | None = None) -> int:
        namespace = self.parser.parse_args(args)
        if namespace.handler:
            handler = self.handlers[namespace.handler]
            return handler.call_handler(self.app, game, namespace)
        self.parser.print_help()
        return 0

    def add_parser_arguments(self):
        self.pre_parser.add_argument(
            "game",
            choices=self.app.tables.games.get_all_ids(),
            help="Name of the game on which to operate.",
            type=str
        )
        self.pre_parser.add_argument(
            "args",
            help="Arguments to pass to the handler.",
            nargs='*'
        )

    def run(self) -> int:
        namespace = self.pre_parser.parse_args()
        exit_code = self.parse_args(
            self.app.tables.games.get_by_id(namespace.game),
            namespace.args
        )
        self.app.tables.session.close()
        return exit_code

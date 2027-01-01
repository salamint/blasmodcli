#!/bin/env python3
import sys

from blasmodcli.application import BlasmodApplication
from blasmodcli.cli import CommandLineInterface
from blasmodcli.config import Configuration
from blasmodcli.controller import *
from blasmodcli.utils import APP_NAME


def main() -> int:
    config = Configuration(APP_NAME)
    app = BlasmodApplication(config)
    cli = CommandLineInterface(app)

    # Game commands
    cli.add_handler(Backup)
    cli.add_handler(CD)
    cli.add_handler(Configure)
    cli.add_handler(Launch)
    cli.add_handler(List)
    cli.add_handler(Search)
    cli.add_handler(Update)

    # Mod commands
    cli.add_handler(Download)
    cli.add_handler(Info)
    cli.add_handler(Install)
    cli.add_handler(Remove)
    cli.add_handler(Uninstall)
    cli.add_handler(Upgrade)

    return cli.run()


if __name__ == '__main__':
    sys.exit(main())

#!/bin/env python3
import sys

from blasmodcli.application import Application
from blasmodcli.config import Configuration
from blasmodcli.utils import APP_NAME


def main() -> int:
    config = Configuration(APP_NAME)
    app = Application(config)
    return app.run()


if __name__ == '__main__':
    sys.exit(main())

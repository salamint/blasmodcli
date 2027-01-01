from blasmodcli.exceptions.controller import UserCancelException
from blasmodcli.utils import Color
from blasmodcli.utils.message import ArrowStyle, Message


def confirmation(message: str, default: bool = True):
    Message.print(ArrowStyle.THICK, Color.YELLOW, message, nl=False)
    if default:
        string = "Y/n"
    else:
        string = "y/N"
    response = input(f" [{string}] ").lower()

    if response == "":
        return default
    return response == "y" or response == "yes"


def accept_or_cancel(message: str, default: bool = True):
    if not confirmation(message, default=default):
        raise UserCancelException("Operation cancelled by the user.")

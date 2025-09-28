
import time

from typing import Dict


def execute_linux_command(device, command: str, activate_delay_when_typing: bool = False) -> Dict:
    """
      Execute a generic command on Linux, pressing ALT+F2 and then launching the input command

      Args:
        :param device: instance of the interaction device
        :param command: command to execute
        :param activate_delay_when_typing: boolean flag to activate the delay between chars, when typing
    """

    print("Opening the command prompt...")

    # start with the magic
    device.press_key_combination(keys=["alt", "f2"])
    time.sleep(1)

    # do we need to go to a URL?
    print(f"Executing command '{command}'...")

    # type the command and press enter
    device.type_text(text=command, activate_delay_when_typing=activate_delay_when_typing)
    device.press_key(char="enter")

    # build the response of the function
    result = {"is_agentic_command": False,
              "executed": True}

    return result

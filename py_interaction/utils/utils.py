
import os
import asyncio
import configparser
import pathlib

from typing import List, Dict

from py_interaction.domain_knowledge import InteractionProtocol
from py_interaction.interaction_device_base_class import InteractionDevice
from py_interaction.vnc.vnc_client import VNCClient

# on the CI/in production there's no GUI, so importing pyautogui will fail...
try:
    from py_interaction.host.host_device import HostDevice
except KeyError:
    HostDevice = None


def async_to_sync(awaitable):
    loop = asyncio.get_event_loop()
    return loop.run_until_complete(awaitable)


def print_py_interaction_version():
    """
      Print the library version
    """

    config = configparser.ConfigParser()

    path = os.path.join(pathlib.Path(__file__).parent.resolve(), "../config/version.ini")
    config.read(path)

    version = config["py_interaction_version"].get("version")

    print(f"Using library py-interaction version {version}")


def get_interaction_device(protocol: str, device_parameters: Dict,
                           test_screenshots_base64: List[str] = None) -> InteractionDevice:
    """
      Initialise an interaction device, depending on the input protocol specified

      Args:
        :param protocol: protocol to use
        :param device_parameters: parameters used to initialise the device
        :param test_screenshots_base64: list of test screenshots.
                    If the list is valid, the interaction device will be "dummy"
    """

    if protocol == InteractionProtocol.VNC:
        device = VNCClient(**device_parameters, test_screenshots_base64=test_screenshots_base64)
    elif protocol == InteractionProtocol.HOST:
        device = HostDevice(**device_parameters, test_screenshots_base64=test_screenshots_base64)
    else:
        raise NotImplementedError(f"Error: interaction protocol {protocol} not implemented")

    return device

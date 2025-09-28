
import time

from typing import Dict


def go_to_url(device, url: str) -> Dict:
    """
      Go to a URL (it is assumed the browser being opened already...)

      Args:
        :param device: instance of the interaction device
        :param url: URL where to go
    """

    # get the width of the screen, first
    screen_width, _ = device.get_screen_size()

    # in the following, all coordinates have been evaluated on a 1920 pixel width screen:
    # we need a scale factor in order to cope with the actual size of the screen
    scale_factor = screen_width/1920

    print(f"Getting to URL {url}...")

    device.click(x=500*scale_factor, y=60*scale_factor)
    time.sleep(0.5)

    device.type_text(text=url)
    time.sleep(3)

    device.press_key("return")
    time.sleep(5)

    # build the response of the function
    result = {"is_agentic_command": False,
              "executed": True}

    return result

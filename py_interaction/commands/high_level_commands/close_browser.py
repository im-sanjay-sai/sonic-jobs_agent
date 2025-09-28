
import time

from typing import Dict


def close_browser(device) -> Dict:
    """
      Close the browser

      Args:
        :param device: instance of the interaction device
    """

    # get the width of the screen, first
    screen_width, _ = device.get_screen_size()

    # in the following, all coordinates have been evaluated on a 1920 pixel width screen:
    # we need a scale factor in order to cope with the actual size of the screen
    scale_factor = screen_width/1920

    print("Closing the browser...")

    device.click(x=1902*scale_factor, y=20*scale_factor)
    time.sleep(1)

    # build the response of the function
    result = {"is_agentic_command": False,
              "executed": True}

    return result

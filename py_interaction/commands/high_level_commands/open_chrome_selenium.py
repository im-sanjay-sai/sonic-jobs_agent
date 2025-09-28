
import time

from typing import Dict


def open_chrome_selenium(device, url: str = None) -> Dict:
    """
      Open Chrome on a Selenium container

      Args:
        :param device: instance of the interaction device
        :param url: URL where to go; if None, the browser will be just opened
    """

    # get the width of the screen, first
    screen_width, _ = device.get_screen_size()

    # in the following, all coordinates have been evaluated on a 1920 pixel width screen:
    # we need a scale factor in order to cope with the actual size of the screen
    scale_factor = screen_width/1920

    print("Opening the browser...")

    # start with the magic
    device.click_right(x=960*scale_factor, y=540*scale_factor)
    time.sleep(1)
    
    device.press_key("down")
    time.sleep(1)
    device.press_key("right")
    time.sleep(1)
    device.press_key("right")
    time.sleep(1)
    device.press_key("right")
    time.sleep(1)
    device.press_key("return")
    time.sleep(3)

    # do we need to go to a URL?
    if url:
        print(f"Getting to URL {url}...")

        device.click(x=500*scale_factor, y=60*scale_factor)
        time.sleep(0.5)

        device.type_text(text=url)
        time.sleep(2)

        device.press_key("return")
        time.sleep(5)

    # build the response of the function
    result = {"is_agentic_command": False,
              "executed": True}

    return result

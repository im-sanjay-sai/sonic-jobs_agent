
import time
import pyautogui
import math
import cv2

import numpy as np

from typing import List, Tuple

from py_interaction.interaction_device_base_class import InteractionDevice, action_decorator
from py_interaction.utils.images import convert_image_to_base64, rescale_image

# map of keys
KEY_MAP = {"backspace": "bsp"}


class HostDevice(InteractionDevice):
    _instance = None
    _last_position_mouse = None
    _current_image = None

    def __new__(cls, target_width: int = None, debug_plot_path: str = None, **_):
        if cls._instance is None:
            print(f"Initialising the host device...")

            # override the new class
            cls._instance = super().__new__(cls)

            # initialise the host client
            cls._instance._initialise_client(target_width=target_width, debug_plot_path=debug_plot_path)

            print(f"Host device correctly initialised")

        return cls._instance

    def _initialise_client(self, target_width: int = None, debug_plot_path: str = None):
        self.target_width = target_width
        self.debug_plot_path = debug_plot_path

        # retrieve the screen width
        screen_width, _ = pyautogui.size()

        # set the scale factor
        self.scale_factor = target_width / screen_width if target_width is not None else None

        # move the mouse to a reference position
        # (it should in the middle of the browser bar on top of the screen)
        self.move(x=int(screen_width / 2),
                  y=int(25 * (screen_width / 1920)))

    @action_decorator
    def click(self, x: int, y: int):
        """
          Left click with the mouse

          Args:
            :param x: x coordinate where to click
            :param y: y coordinate where to clic
        """

        # move the mouse to the desired position
        self.move(x=x, y=y)
        time.sleep(0.5)

        # press the left button
        pyautogui.leftClick()
        time.sleep(0.5)

    @action_decorator
    def click_right(self, x: int, y: int):
        """
          Right click with the mouse

          Args:
            :param x: x coordinate where to click
            :param y: y coordinate where to click
        """

        # move the mouse to the desired position
        self.move(x=x, y=y)
        time.sleep(0.5)

        # press the left button
        pyautogui.rightClick()
        time.sleep(0.5)

    @action_decorator
    def press_key(self, char: str):
        """
          Presses a single key on the keyboard

          Args:
            :param char: keyboard key to press
        """

        pyautogui.press(KEY_MAP.get(char.lower(), char))

    @action_decorator
    def move(self, x: int, y: int):
        """
          Moves a mouse to some coordinates in the screen, in "more human than human" way
          https://www.youtube.com/watch?v=E0E0ynyIUsg

          Args:
            :param x: x coordinate where to move the cursor
            :param y: y coordinate where to move the cursor
        """

        x = self.update_coordinate(coordinate=x)
        y = self.update_coordinate(coordinate=y)

        pyautogui.moveTo(x=x, y=y, duration=1)

    @action_decorator
    def scroll(self, scroll_position: Tuple[int, int], scroll_delta: Tuple[int, int] = None, num_ticks: int = None):
        """
          Scroll the page. Please note that just vertical scrolling is supported for now

          Args:
            :param scroll_position: [x, y] coordinates of the position where to scroll
            :param scroll_delta: [delta_x, delta_y] quantities in pixels to scroll,
                        along the horizontal and vertical axes.
                        It is meant to be an alternative to the num_ticks parameter
            :param num_ticks: number of thinks to execute.
                        It is meant to be an alternative to the scroll_delta parameter
        """

        # move to the point prescribed:
        # please note that rescaling of coordinates will be done within the function call
        # But first, check whether we got a valid scroll position: else, just proceed scrolling
        if scroll_position and scroll_position[0] and scroll_position[1]:
            self.move(x=scroll_position[0], y=scroll_position[1])

        # scrolling by number of ticks as the priority
        if num_ticks is not None:
            for _ in range(abs(num_ticks)):
                print("Executing a tick to scroll...")

                # scroll the mouse by a tick up or down
                pyautogui.scroll(-int(math.copysign(1, num_ticks)))

        # check whether we have a valid scroll delta
        elif scroll_delta is not None:
            # rescale the scrolls
            # scroll_x = self.update_coordinate(coordinate=scroll_delta[0])
            scroll_y = self.update_coordinate(coordinate=scroll_delta[1])

            if scroll_y != 0:
                # scroll the mouse by a tick up or down
                pyautogui.scroll(-int(math.copysign(1, scroll_y)))

        # no joy, this time
        else:
            print("Error: no valid scroll options have been provided. No scrolling is performed")

    @action_decorator
    def drag(self, location_xy: Tuple[int, int], location_xy_2: Tuple[int, int]):
        """
          Drag with the mouse from a point, to another

          Args:
            :param location_xy: [x, y] coordinates of the initial position where to start the drag
            :param location_xy_2: [x, y] coordinates of the target position where to end the drag
        """

        # unzip the initial and final coordinates
        x, y = location_xy
        x2, y2 = location_xy_2

        # move to the initial coordinates, and click (holding!) the left button
        # Please note we use the non-rescaled coordinates here,
        # since rescaling is done in the function which moves the pointer
        self.move(x=x, y=y)
        time.sleep(0.2)

        # press the mouse
        pyautogui.mouseDown()

        # drag the mouse to the target position
        pyautogui.dragTo(x=x2, y=y2, duration=2)

        # release the mouse
        pyautogui.mouseUp()

    @action_decorator
    def press_key_combination(self, keys: List[str]):
        """
          Presses a set of keys on the keyboard

          Args:
            :param keys: list of keyboard keys to press
        """

        # remap the keys
        mapped_keys = [KEY_MAP.get(key.lower(), key).lower() for key in keys]

        # press all keys
        pyautogui.hotkey(mapped_keys)

    def take_screenshot(self) -> np.array:
        """
          Take a screenshot of the screen, and returns it as an array.
          Please note that openCV is used to create it, i.e. the images is encoded in BGR colour scheme
        """

        # take a screenshot
        screenshot = pyautogui.screenshot()

        # open the image
        img_array = np.array(screenshot)

        image = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)

        # check whether we must resize the screenshot
        if self.scale_factor is not None:
            # prefer INTER_AREA interpolation for shrinking the image and INTER_CUBIC for upscaling
            image = \
                rescale_image(image=image, scale_factor=self.scale_factor,
                              interpolation_method=cv2.INTER_AREA if self.scale_factor < 1. else cv2.INTER_CUBIC)

        return image

    def get_screenshot_base64(self) -> str:
        """
          Take a screenshot of the screen, and returns it as a base64-encoded string
        """

        # take a screenshot
        screenshot = self.take_screenshot()

        # convert the image to base64
        screenshot_base64 = convert_image_to_base64(image=screenshot)

        return screenshot_base64

    def get_screen_size(self) -> Tuple[int, int]:
        """
          Returns width/height of the screen
        """

        # get the screen size
        screen_width, screen_height = pyautogui.size()

        # apply the scaling factor, if needed
        if self.scale_factor is not None:
            screen_width *= self.scale_factor
            screen_height *= self.scale_factor

        return int(screen_width), int(screen_height)

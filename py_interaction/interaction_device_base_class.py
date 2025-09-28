
import time
import random

from abc import ABC, abstractmethod
from typing import List, Tuple, Dict

from py_interaction.commands.command_interpreter import execute_command
from py_interaction.utils.images import save_base64_image_to_uri


class InteractionDevice(ABC):
    scale_factor = None
    request_tracking: str = ""
    dummy_session = False

    def is_dummy_session(self):
        return self.dummy_session

    @abstractmethod
    def click(self, x: int, y: int):
        """
          Base method to click left with the mouse

          Args:
            :param x: x coordinate where to click
            :param y: y coordinate where to click
        """
        pass

    @abstractmethod
    def click_right(self, x: int, y: int):
        """
          Base method to click right with the mouse

          Args:
            :param x: x coordinate where to click
            :param y: y coordinate where to click
        """
        pass

    @abstractmethod
    def press_key(self, char: str):
        """
          Base method to press a key on the keyboard

          Args:
            :param char: keyboard key to press
        """
        pass

    @abstractmethod
    def move(self, x: int, y: int):
        """
          Base method to move the cursor to a position

          Args:
            :param x: x coordinate where to move the cursor
            :param y: y coordinate where to move the cursor
        """
        pass

    @abstractmethod
    def scroll(self, scroll_position: Tuple[int, int], scroll_delta: Tuple[int, int], num_ticks: int):
        """
          Base method to scroll the page

          Args:
            :param scroll_position: [x, y] coordinates of the position where to scroll
            :param scroll_delta: [delta_x, delta_y] quantities in pixels to scroll,
                        along the horizontal and vertical axes.
                        It is meant to be an alternative to the num_ticks parameter
            :param num_ticks: number of thinks to execute.
                        It is meant to be an alternative to the scroll_delta parameter
        """
        pass

    @abstractmethod
    def drag(self, location_xy: Tuple[int, int], location_xy_2: Tuple[int, int]):
        """
          Base class to drag with the mouse from a point, to another

          Args:
            :param location_xy: [x, y] coordinates of the initial position where to start the drag
            :param location_xy_2: [x, y] coordinates of the target position where to end the drag
        """
        pass

    @abstractmethod
    def press_key_combination(self, keys: List[str]):
        """
          Base method to press a set of keys on the keyboard

          Args:
            :param keys: list of keyboard keys to press
        """
        pass

    @abstractmethod
    def take_screenshot(self):
        """
          Take a screenshot of the screen, and returns it as a numpy array
        """
        pass

    @abstractmethod
    def get_screenshot_base64(self):
        """
          Take a screenshot of the screen, and returns it as a base64-encoded string
        """
        pass

    @abstractmethod
    def get_screen_size(self):
        """
          Returns width/height of the screen
        """
        pass

    def type_text(self, text: str, activate_delay_when_typing: bool = True):
        """
          Type text using the keyboard

          Args:
            :param text: text to type
            :param activate_delay_when_typing: boolean flag to command a random delay
                        when typing each char of the input text
        """

        for char in text:
            self.press_key(char=char)

            if activate_delay_when_typing:
                time.sleep(random.uniform(0.05, 0.2))

    def double_click(self, x: int, y: int):
        """
          Double click with the mouse!

          Args:
            :param x: x coordinate where to click
            :param y: y coordinate where to click
        """

        # du click is megl che uan!
        self.click(x=x, y=y)
        self.click(x=x, y=y)

    def update_coordinate(self, coordinate: float) -> int:
        """
          Update the input coordinate by the scale factor, if needed

          Args:
            :param coordinate: input coordinate to update
        """

        if self.scale_factor is not None:
            coordinate *= 1./self.scale_factor

        return int(coordinate)

    def execute_command(self, command: str, command_parameters: Dict = None) -> Dict:
        """
          Execute a single command

          Args:
            :param command: input command to execute
            :param command_parameters: map of command parameters

          Returns:
            a dictionary with some relevant information about the outcome of the execution
        """

        return execute_command(device=self, command=command, command_parameters=command_parameters)

    def save_screenshot_to_file(self, out_path: str):
        """
          Take a screenshot of the screen, and save it to an output path

          Args:
            :param out_path: output URI where to save the current screenshot
        """

        # take a screenshot
        image_base64 = self.get_screenshot_base64()

        # save the screenshot
        save_base64_image_to_uri(image_base64=image_base64,
                                 out_plot_path=out_path)


def action_decorator(decorated_func):
    """
      A little innocent decorator to perform some operations before and after actions
    """

    def wrapper(self, *args, **kwargs):
        response = decorated_func(self, *args, **kwargs)

        # encode the response
        return response

    return wrapper

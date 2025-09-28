
import io
import os
import math
import time
import random
import cv2

import numpy as np

from vncdotool import api
from typing import List, Tuple

from py_interaction.interaction_device_base_class import InteractionDevice, action_decorator
from py_interaction.utils.images import convert_image_to_base64, rescale_image


# map of keys to remap commands in the vncdotool idiom
KEY_MAP = {"backspace": "bsp",
           "cmd": "alt",
           "arrowleft": "left",
           "arrowright": "right",
           "arrowup": "up",
           "arrowdown": "down",
           "pageup": "pgup",
           "pagedown": "pgdn",
           "capslock": "caplk",
           "insert": "ins",
           "option": "alt",
           "win": "super"}


class VNCClient(InteractionDevice):
    _instance = None
    _last_position_mouse = None
    _current_image = None

    def __new__(cls, host: str = None, port: int = None, password: str = None, target_width: int = None,
                debug_plot_path: str = None, **_):
        # form the key representing the requested VNC client
        current_key = f"{host}_{port}_{target_width}" if host and port else None

        if cls._instance is None:
            print(f"Initialising the VNC connection with key {current_key}...")

            # override the new class
            cls._instance = super().__new__(cls)

            # initialise the connection with the VNC session
            cls._instance._initialise_client(host=host, port=port, password=password, target_width=target_width,
                                             debug_plot_path=debug_plot_path)

            print(f"VNC connection correctly initialised")
        elif current_key is not None and current_key != cls._instance.key:
            print(f"Requested new connection with key {current_key}")
            cls._instance._reinitialise_client(host=host, port=port, password=password,
                                               target_width=target_width, debug_plot_path=debug_plot_path)

        return cls._instance

    def _initialise_client(self, host: str, port: int, password: str = None, target_width: int = None,
                           debug_plot_path: str = None):
        """
          Initialise a new connection
        """

        # form the key
        current_key = f"{host}_{port}_{target_width}"

        self.key = current_key

        self.target_width = target_width
        self.debug_plot_path = debug_plot_path
        self.client = None

        # initialise the connection with the VNC session
        self.client = api.connect(f"{host}::{port}", password=password)

        # take a screenshot and save it in memory:
        # that's needed in order to retrieve the screen size
        b = io.BytesIO()
        b.name = "temp_screenshot.png"
        self.client.captureScreen(b)

        screen_width, _ = self.client.screen.size

        # set the scale factor
        self.scale_factor = target_width/screen_width if target_width is not None else None

        # set an empty request_tracking, that will be used by the "move" function below
        self.request_tracking = ""

        # move the mouse to a reference position
        # (it should in the middle of the browser bar on top of the screen)
        self.move(x=int(screen_width/2),
                  y=int(25*(screen_width/1920)))

    def _reinitialise_client(self, host: str, port: int, password: str = None, target_width: int = None,
                             debug_plot_path: str = None):
        """
          Reinitialise a connection, terminating the old one (if present)
        """

        # disconnect from the previous client
        if self.client is not None:
            print(f"Disconnecting from connection with key {self.key}...")
            self.client.disconnect()
            self.key = None

        # initialize the new client connection
        self._initialise_client(host=host, port=port, password=password, target_width=target_width,
                                debug_plot_path=debug_plot_path)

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
        self.client.mousePress(1)
        time.sleep(0.5)

        # release the button
        self.client.mouseUp(1)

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

        # press the right button
        self.client.mousePress(3)
        time.sleep(0.5)

        # release the button
        self.client.mouseUp(3)

    @action_decorator
    def press_key(self, char: str):
        """
          Presses a single key on the keyboard

          Args:
            :param char: keyboard key to press
        """

        self.client.keyPress(KEY_MAP.get(char.lower(), char))

    @action_decorator
    def move(self, x: int, y: int):
        """
          Moves a mouse to some coordinates in the screen, in "more human than human" way
          https://www.youtube.com/watch?v=E0E0ynyIUsg

          Args:
            :param x: x coordinate where to move the cursor
            :param y: y coordinate where to move the cursor
        """

        # set the current position of the mouse, and rescale it
        # In case the current position is not available, set "almost" to the target one:
        # almost, so that we trigger the movement magic
        current_position = self._last_position_mouse if self._last_position_mouse else (x-1, y-1)
        current_position = (self.update_coordinate(coordinate=current_position[0]),
                            self.update_coordinate(coordinate=current_position[1]))

        # set the target position of the mouse
        target_position = (self.update_coordinate(coordinate=x),
                           self.update_coordinate(coordinate=y))

        # get the slope of the x and y movement
        x_slope = math.copysign(1, target_position[0] - current_position[0])
        y_slope = math.copysign(1, target_position[1] - current_position[1])

        # get the screen width
        screen_width, _ = self.client.screen.size

        # calculate an intermediate position, going a bit further the target one
        intermediate_position = \
            (abs(target_position[0] + random.uniform(10, 20)*x_slope*(screen_width/1920)),
             abs(target_position[1] + random.uniform(10, 20)*y_slope*(screen_width/1920)))

        print("Moving the mouse, including some recoil")

        # start taking time
        start_time = time.perf_counter()

        # move the cursor into a more human than human way
        self.move_more_human_than_human(current_position=current_position,
                                        target_position=intermediate_position,
                                        iterations_debug_plot=100)

        # move the cursor into a more human than human way
        self.move_more_human_than_human(current_position=intermediate_position,
                                        target_position=target_position,
                                        iterations_debug_plot=2)

        # evaluate the elapsed time
        elapsed_time = round(time.perf_counter() - start_time, 3)

        print(f"Moved the mouse in {elapsed_time} s")

        # update the last position of the mouse:
        # please note we must use the non-rescaled coordinates here!
        self._last_position_mouse = (x, y)

        # take a screenshot at the end of the movement
        if self.debug_plot_path:
            plot_path = \
                os.path.join(self.debug_plot_path,
                             f"screenshot_{self.request_tracking}_{start_time}_click.png")
            self.save_screenshot_to_file(out_path=plot_path)

    def move_more_human_than_human(self, current_position: Tuple[int, int], target_position: Tuple[int, int],
                                   debug_plot_path_pattern: str = "", iterations_debug_plot: int = 50):
        """
          Move the cursor into a more human than human way

          Args:
            :param current_position: initial, current position of the movement
            :param target_position: target position
            :param debug_plot_path_pattern: pattern for the plot file paths
            :param iterations_debug_plot: number of iterations between subsequent plots
        """

        # get the delta we must cover on both coordinates
        delta_x = abs(target_position[0] - current_position[0])
        delta_y = abs(target_position[1] - current_position[1])

        # determine the delta x and y per step:
        # we want to move of 1 pixel at step along the coordinate with larger delta,
        # and move along the other coordinate
        if delta_x >= delta_y > 0:
            step_x = math.copysign(1, target_position[0] - current_position[0])
            step_y = \
                delta_y * math.copysign(1, target_position[1] - current_position[1])/abs(delta_x) \
                    if delta_y != 0. else 0
        elif 0 <= delta_x < delta_y:
            step_x = \
                delta_x * math.copysign(1, target_position[0] - current_position[0])/abs(delta_y) \
                    if delta_x != 0. else 0
            step_y = math.copysign(1, target_position[1] - current_position[1])
        else:
            # both deltas are null:
            # whatever, let's abort the mission...
            current_position = target_position
            step_x = 0
            step_y = 0

        # get the screen width
        screen_width, _ = self.client.screen.size

        # evaluate how much we have to sleep between steps:
        # - on a 1920 pixel width screen, 100 pixels of distance are cross in about 0.1 seconds
        # - when moving the mouse, we'll move on both coordinates: let's say we'll move on a diagonal path,
        #   meaning we'll advance of about sqrt(2) = 1.41 pixels at every iteration
        #
        # At this stage we compute a correction factor that we'll multiply by the 100-pixels-movement duration,
        # so that we can randomise the average duration of 0.1 s while moving the mouse
        sleep_time_factor = 1. / (100*(screen_width/1920) / 1.4)

        # just an innocent safeguard: the movement can't take longer than 10 s...
        max_num_iterations = int(10/(0.1 * sleep_time_factor))
        idx = 0

        # continue until the end of the World
        while math.dist(current_position, target_position) > 1.4 \
                and idx < max_num_iterations:
            # advance with the counter
            idx += 1

            # determine the new coordinates:
            # plase note we want to keep float numbers here, since steps can be floats
            new_x = current_position[0] + step_x
            new_y = current_position[1] + step_y

            # move the mouse
            self.client.mouseMove(x=int(new_x), y=int(new_y))

            # update the current position
            current_position = (new_x, new_y)

            # wait a bit
            time.sleep(random.uniform(0.08, 0.12) * sleep_time_factor)

            # save a debug plot every 100 iterations, if we need to
            if self.debug_plot_path and debug_plot_path_pattern:
                if idx % iterations_debug_plot == 0:
                    plot_path = \
                        os.path.join(self.debug_plot_path,
                                     f"{debug_plot_path_pattern}_click_{idx}_loop.png")
                    self.save_screenshot_to_file(out_path=plot_path)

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

                # if the number of ticks is positive we must scroll down, else up
                mouse_button = 5 if num_ticks > 0 else 4

                self.client.mouseDown(mouse_button)
                time.sleep(0.2)

                self.client.mouseUp(mouse_button)

        # check whether we have a valid scroll delta
        elif scroll_delta is not None:
            # rescale the scrolls
            # scroll_x = self.update_coordinate(coordinate=scroll_delta[0])
            scroll_y = self.update_coordinate(coordinate=scroll_delta[1])

            if scroll_y != 0:
                # perform a tick every 200 pixels of delta
                for _ in range(int(abs(scroll_y)/200) + 1):
                    print("Executing a tick to scroll...")

                    # mouse button to use, for scrolling up either down
                    mouse_button = 5 if scroll_y > 0 else 4

                    self.client.mouseDown(mouse_button)
                    time.sleep(0.2)

                    self.client.mouseUp(mouse_button)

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
        self.client.mouseDown(1)
        time.sleep(0.2)

        # rescale the coordinates
        # Please note that we use the move function builtin in the library
        # and not the more-human-than-human implementation of the current class:
        # that's why we need to rescale coordinates here
        x_rescaled = self.update_coordinate(coordinate=x)
        y_rescaled = self.update_coordinate(coordinate=y)
        x2_rescaled = self.update_coordinate(coordinate=x2)
        y2_rescaled = self.update_coordinate(coordinate=y2)

        # number of steps for the drag
        steps = 10

        # move the cursor
        for i in range(1, steps + 1):
            self.client.mouseMove(int(x_rescaled + (x2_rescaled - x_rescaled) * i // steps),
                                  int(y_rescaled + (y2_rescaled - y_rescaled) * i // steps))
            time.sleep(0.05)

        # release the cursor
        self.client.mouseUp(1)

    @action_decorator
    def press_key_combination(self, keys: List[str]):
        """
          Presses a set of keys on the keyboard

          Args:
            :param keys: list of keyboard keys to press
        """

        # remap the keys
        mapped_keys = [KEY_MAP.get(key.lower(), key).lower() for key in keys]

        # press down all keys
        for key in mapped_keys:
            self.client.keyDown(key)

        # release all keys
        for key in reversed(mapped_keys):
            self.client.keyUp(key)

    def take_screenshot(self) -> np.array:
        """
          Take a screenshot of the screen, and returns it as an array.
          Please note that openCV is used to create it, i.e. the images is encoded in BGR colour scheme
        """

        # take a screenshot and save it in memory
        b = io.BytesIO()
        b.name = 'screenshot.png'
        self.client.captureScreen(b)

        # open the image
        img_array = np.frombuffer(b.getvalue(), dtype=np.uint8)

        image = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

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
        screen_width, screen_height = self.client.screen.size

        # apply the scaling factor, if needed
        if self.scale_factor is not None:
            screen_width *= self.scale_factor
            screen_height *= self.scale_factor

        return int(screen_width), int(screen_height)

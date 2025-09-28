
import cv2
import base64

import numpy as np

from typing import Union
from urllib.parse import urlparse

from py_interaction.utils.s3 import upload_image_array_to_s3_png, get_object_file_bytes_from_uri


def save_base64_image_to_uri(image_base64: str, out_plot_path: str):
    """
      Save to a URI an input image, provided in base64 format

      Args:
        :param image_base64: image to save, in base64 format
        :param out_plot_path: path where to save the debug plot
    """

    print(f"Saving image to URI {out_plot_path}...")

    # check whether we have an input S3 URI, where to save the image
    if out_plot_path.startswith("s3://"):
        # decode the base64 string and convert it to a numpy array
        image_array = np.frombuffer(base64.b64decode(image_base64), np.uint8)

        # decode the numpy array
        image_array = cv2.imdecode(image_array, cv2.IMREAD_COLOR)  # noqa

        o = urlparse(out_plot_path, allow_fragments=False)
        s3_bucket_name = o.netloc
        s3_path: str = o.path[1:]

        # upload the image to S3
        upload_image_array_to_s3_png(image_array=image_array,
                                     bucket_name=s3_bucket_name,
                                     s3_key=s3_path,
                                     image_colour_space="bgr")
    else:
        # save the file to a local path
        with open(out_plot_path, "wb") as f:
            f.write(base64.b64decode(image_base64))


def get_image_bgr(image_base64=None, image_uri: str = None) -> Union[np.array, None]:
    """
      Get the image in BGR format

      Returns:
        the image in BGR format
    """

    image_decoded_bgr = None

    if image_base64:
        try:
            image_decoded_bgr = decode_base64_image(image_base64=image_base64)
        except Exception as e:
            print(f"Critical error while attempting to decode base64 image")
            print(e)
    elif image_uri:
        file_bytes = get_object_file_bytes_from_uri(uri=image_uri)

        if file_bytes is not None:
            # fill an array with the byte representation
            print(f"filebytes is None? {file_bytes is None}")
            print(f"About to convert {len(file_bytes)} to np array...")
            im_arr = np.frombuffer(file_bytes, dtype=np.uint8)
            print(f"Conversion done.")

            try:
                # convert the image to the openCV format
                # keep in mind this is a BGR colour space, not RGB ;-)
                print(f"About to decode image...")
                image_decoded_bgr = cv2.imdecode(im_arr, flags=cv2.IMREAD_COLOR)
                print(f"Decoding done.")
            except Exception as e:
                print(f"Error: error in decoding the image, "
                      f"most probably because the image file is either empty or malformed")
                print(e)

            if image_decoded_bgr is None:
                print(f'get_image_bgr(): cv2.imdecode returned None, likely the image file is malformed!')

    return image_decoded_bgr


def decode_base64_image(image_base64, convert_BGR_to_RGB=False) -> np.array:
    """
      Decode an input image in base64 representation
      to a plain nparray (à-la openCV)

      Args:
        :param image_base64: input image in base64 representation
        :param convert_BGR_to_RGB: boolean flag to convert the image
                    from BGR to RGB representation
    """

    # convert the input image in byte representation
    im_bytes = base64.b64decode(image_base64)

    # fill an array with the byte representation
    im_arr = np.frombuffer(im_bytes, dtype=np.uint8)

    # convert the image to the openCV format
    # keep in mind this is a BGR colour space, not RGB ;-)
    image = cv2.imdecode(im_arr, flags=cv2.IMREAD_COLOR)

    if convert_BGR_to_RGB:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    return image


def convert_image_to_base64(image: np.array, encoding_format: str = ".png") -> str:
    """
      Convert an input image to base64

      Args:
        :param image: the image
        :param encoding_format: encoding format to use

      Returns:
        the image in base64
    """

    # encode the image to the specific format we need
    _, im_arr = cv2.imencode(encoding_format, image)
    im_bytes = im_arr.tobytes()

    # encode the bytes to base64 representation, and decode it to string
    im_b64 = base64.b64encode(im_bytes).decode("utf-8")

    return im_b64


def rescale_image(image: np.ndarray, scale_factor: float, interpolation_method=cv2.INTER_AREA) -> np.ndarray:
    """
    Function that takes as input an image in array format and rescales it by a specified input factor keeping
    its original aspect ratio.

    Args:
        image: image to rescale in array format
        scale_factor: rescaling factor, float. In the range [0.0, 1.0[ the image gets reduced in size, while in the
                      range ]1.0, +inf[ it gets enlarged.
        interpolation_method: interpolation method to use
    """
    if scale_factor <= 0:
        raise ValueError("Argument 'scale_factor' must be in the range [0, +inf[.")

    # Get the dimensions of the image
    height, width = image.shape[0], image.shape[1]

    # Calculate new dimensions
    new_width = int(width * scale_factor)
    new_height = int(height * scale_factor)

    # Rescale the image
    rescaled_image = cv2.resize(image, (new_width, new_height), interpolation=interpolation_method) # noqa

    return rescaled_image

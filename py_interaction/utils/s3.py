
import cv2
import boto3
import time
import random

import numpy as np

from urllib.parse import urlparse
from urllib.request import urlopen

s3 = boto3.resource("s3")
s3_client = boto3.client("s3")


def upload_image_array_to_s3_png(image_array: np.array, bucket_name: str, s3_key: str, image_colour_space: str = "bgr"):
    """
    Uploads an image array to an S3 bucket in .png format.

    Args:
         image_array (numpy.ndarray): The image as a numpy array.
         bucket_name (str): The name of the S3 bucket.
         s3_key (str): The path in the S3 bucket where the image will be uploaded.
                       It comprises both the directory and the filename of the image (e.g. "directory/image.png").
         image_colour_space: colour space of the input image
    """

    # in case we have an RGB image as input, convert it to BGR
    if image_colour_space == "rgb":
        image_array = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
    elif image_colour_space != "bgr":
        raise Exception(f"Error: colour space of the input image is \'{image_colour_space}\' "
                        f"and its upload is not supported")

    # Convert the image array to PNG format using OpenCV
    success, buffer = cv2.imencode(".png", image_array)

    if not success:
        raise Exception("Error: Could not convert the image array to PNG format.")

    # Convert the buffer to bytes
    image_bytes = buffer.tobytes()

    # Upload the image to S3
    s3_client.put_object(Bucket=bucket_name, Key=s3_key, Body=image_bytes, ContentType='image/png')


def get_object_file_bytes_from_uri(uri: str):
    """
      Get the object as byte stream

      Args:
        :param uri: URI from where to download the file bytes

      Returns:
        the object as byte stream
    """

    file_bytes = None
    i_attempt = 0
    num_max_attempts = 4

    while i_attempt <= num_max_attempts and file_bytes is None:
        i_attempt += 1

        try:
            parsed_url = urlparse(uri)

            scheme = parsed_url.scheme

            if scheme == "s3":
                print(f"Getting image from S3 ({uri})...")
                s3_bucket = parsed_url.netloc
                s3_path: str = parsed_url.path[1:]

                file_bytes = get_file_bytes(s3_bucket, s3_path)

            elif scheme == "http" or scheme == "https":
                print(f"Getting object from http(s) ({uri})...")
                try:
                    with urlopen(uri) as response:
                        file_bytes = response.read()
                except Exception as e:
                    raise e

            elif scheme in ["file", ""]:
                print(f"Getting object from file ({uri})...")
                with open((parsed_url.hostname if parsed_url.hostname else '') + parsed_url.path, "rb") as response:
                    file_bytes = response.read()

            else:
                print(f"Protocol {scheme} not supported, aborting")
                break

        except Exception as e:
            if i_attempt == num_max_attempts:
                print(f"Critical error while attempting to download the object from URI: {uri}")
                print(e)
                raise e

            # If the maximum number of attempts has not been reached, try again
            else:
                print(f"Error while attempting to download the object from URI: {uri}")

                # Compute the sleep time by adding a random uniform perturbation between 0 and 3 seconds
                # (try to distribute the concurrent requests to the server)
                sleep_seconds = 5 + random.uniform(0, 3)
                time.sleep(sleep_seconds)

    return file_bytes


def get_file_bytes(bucket_name: str, object_key: str):
    """
        Download an object from an Amazon S3 bucket to a byte stream

        Args:
            bucket_name: bucket name on the S3 bucket
            object_key: input object key on the S3 bucket
    """

    # connect to the S3 bucket
    bucket = s3.Bucket(bucket_name)

    # get the object instance on S3
    s3_object = bucket.Object(object_key)

    streaming_body = s3_object.get()['Body']

    streaming_body_bytes = streaming_body.read()

    return streaming_body_bytes

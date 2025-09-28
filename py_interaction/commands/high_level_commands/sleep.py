
import time

from typing import Dict


def sleep(seconds: int) -> Dict:
    """
      Take a breath
    """

    time.sleep(seconds)

    # build the response of the function
    result = {"is_agentic_command": False,
              "executed": True}

    return result

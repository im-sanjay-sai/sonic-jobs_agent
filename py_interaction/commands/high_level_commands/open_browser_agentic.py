
import json
import os

from typing import Dict
from pathlib import Path


def open_browser_agentic(browser_name: str = "chrome", url: str = None) -> Dict:
    """
      Open a browser using an agentic manner

      Args:
        :param browser_name: name of the browser to use
        :param url: URL where to go; if None, the browser will be just opened
    """

    # get the current directory
    current_dir = Path(os.path.dirname(os.path.realpath(__file__)))
    
    # load the supervisor and executor prompts
    supervisor_prompt = \
        open(os.path.join(current_dir, f"../command_agent_prompts/open_browser_supervisor_prompt.txt"), "r").read()
    executor_prompt = \
        open(os.path.join(current_dir, f"../command_agent_prompts/open_browser_executor_prompt.txt"), "r").read()

    # load the default configuration for the Supervisor
    supervisor_config_uri = \
        os.path.join(current_dir, f"../command_agent_configurations/default_supervisor.json")

    # build the response of the function
    result = {"is_agentic_command": True,
              "supervisor_prompt": supervisor_prompt,
              "executor_prompt": executor_prompt,
              "base_knowledge": json.dumps({"browser_name": browser_name,
                                            "url": url}),
              "supervisor_config_uri": supervisor_config_uri,
              "termination_success_message": "PROCESS_COMPLETED",
              "termination_failure_messages": ["PROCESS_FAILED"],
              "executed": False}

    return result

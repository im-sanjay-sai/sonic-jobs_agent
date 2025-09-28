
import re

from typing import Dict

from py_interaction.commands.high_level_commands.open_chrome_selenium import open_chrome_selenium
from py_interaction.commands.high_level_commands.close_browser import close_browser
from py_interaction.commands.high_level_commands.go_to_url import go_to_url
from py_interaction.commands.high_level_commands.sleep import sleep
from py_interaction.commands.high_level_commands.open_browser_agentic import open_browser_agentic
from py_interaction.commands.high_level_commands.execute_linux_command import execute_linux_command

# a few regexes, because you know, we like them
COMMAND_REGEX = re.compile(r'(?P<command>[a-z_.]+) *\((?P<parameters>.+)?\)')
MATH_OPERATIONS_REGEX = re.compile(r'(?P<operand1>\d+\.?\d*) *(?P<operator>[+\-*/]) *(?P<operand2>\d+\.?\d*)')

# dictionary to map math operations
MATH_SOLVERS = {
    "+": lambda op1, op2: op1+op2,
    "-": lambda op1, op2: op1-op2,
    "*": lambda op1, op2: op1*op2,
    "/": lambda op1, op2: op1/op2,
}


# dictionary of mapped commands
COMMAND_EXECUTORS = {
    # basic commands
    "mouse.click_to":
        lambda device, *params:
        device.click(x=int(float(params[0])), y=int(float(params[1]))),
    "mouse.right_click_to":
        lambda device, *params:
        device.click_right(x=int(float(params[0])), y=int(float(params[1]))),
    "keyboard.press":
        lambda device, *params:
        device.press_key(char=str(*[param.strip('\'\"') for param in params])),
    "keyboard.write":
        lambda device, *params:
        device.type_text(text=params[0].strip('\'\"')),

    # high level commands
    "open_chrome_selenium":
        lambda device, *params:
        open_chrome_selenium(device=device, url=params[0].strip('\'\"') if len(params) > 0 else None),
    "close_browser":
        lambda device, *_:
        close_browser(device=device),
    "go_to_url":
        lambda device, *params:
        go_to_url(device=device, url=params[0].strip('\'\"') if len(params) > 0 else None),
    "execute_linux_command":
        lambda device, *params:
        execute_linux_command(device=device, command=params[0].strip('\'\"') if len(params) > 0 else None,
                              activate_delay_when_typing=bool(params[1]) if len(params) > 1 else False),

    # agentic commands
    "open_browser_agentic":
        lambda _, *params:
        open_browser_agentic(browser_name=params[0].strip('\'\"') if len(params) > 0 else None,
                             url=params[1].strip('\'\"') if len(params) > 1 else None),

    # other commands
    "sleep":
        lambda _, *params:
        sleep(seconds=int(params[0]))
}


def execute_command(device, command: str, command_parameters: Dict = None) -> Dict:
    """
      Execute a single command

      Args:
        :param device: device to command
        :param command: input command to execute
        :param command_parameters: map of command parameters

      Returns:
        a dictionary with some relevant information about the outcome of the execution
    """

    # strip the command, you never know...
    command = command.strip()

    print(f"Start executing command {command}")

    # parse parameters, if any in the current command
    if "#" in command:
        if not command_parameters:
            raise AttributeError(f"Errors: parameters are used in the command ({command}), "
                                 f"but no parameter map was passed!")

        # loop over the parameters present in the map
        for param_name, param_value in command_parameters.items():
            # in case the parameter doesn't start with #, add it
            if not param_name.startswith("#"):
                param_name = "#" + param_name

            # replace the parameter name in the input command with the mapped value
            command = command.replace(param_name, str(param_value))

    # finally execute the damn command
    result = interpret_command(command=command, device=device)

    if result["executed"]:
        print(f"Command {command} successfully executed")

    return result


def interpret_command(command: str, device) -> Dict:
    """
      Interpret and execute an input command

      Args:
        :param command: command to execute
        :param device: instance of the device to use
    """

    print(f"Interpreting command string: {command}")

    # get command name and parameters
    command = command.strip()
    parse_res = COMMAND_REGEX.match(command)

    if parse_res:
        command_str = parse_res.groupdict()["command"].strip()
        parameters_str = parse_res.groupdict()["parameters"]
        
        # parameters might be None, that's we strip the string only here
        if parameters_str:
            parameters_str.strip()
        else:
            parameters_str = ""

        print(f"Command string: {command_str}")
        print(f"Parameters string: {parameters_str}")

        # solve inner basic math operations, in case we got valid parameters
        if parameters_str:
            parameters_str = parse_math(parameters_str=parameters_str)

        # now perform the command
        if command_str in COMMAND_EXECUTORS:
            print(f"Executing command {command_str} with parameters {parameters_str}...")

            # retrieve the command function
            command_func = COMMAND_EXECUTORS[command_str]
            
            # parse the parameters
            parameters = [p.strip() for p in parameters_str.split("@@@")]
            result = command_func(device, *parameters)
        else:
            # the input command is not supported, what a shame!
            logger.error(f"Error in interpreting script, command not supported: {command_str}")
            raise NotImplementedError(f"Command {command_str} not supported!")
    else:
        # we didn't manage to parse the input command, what a shame!
        error_msg = f"Command string could not be interpreted: {command}"
        logger.error(error_msg)
        raise NotImplementedError(error_msg)

    return result


def parse_math(parameters_str: str) -> str:
    """
      Parse math operations in the input parameters
      
      Args:
        :param parameters_str: string of input parameters
    """
    
    math_operations = list(MATH_OPERATIONS_REGEX.finditer(parameters_str))

    if math_operations:
        print(f"Found math operations to solve")
        print(f"Parameters before math interpretation: {parameters_str}")

        # start from the rightmost operation
        for math_operation in reversed(math_operations):
            operand1 = math_operation.groupdict()["operand1"].strip()
            operator = math_operation.groupdict()["operator"].strip()
            operand2 = math_operation.groupdict()["operand2"].strip()

            span_start = math_operation.start()
            span_end = math_operation.end()

            print(f'Math operation, operand1 = {operand1}')
            print(f'Math operation, operator = {operator}')
            print(f'Math operation, operand2 = {operand2}')

            operand1 = float(operand1)
            operand2 = float(operand2)

            if operator not in MATH_SOLVERS:
                logger.error(f"Error in interpreting script, operator not supported: {operator}")
                raise NotImplementedError(f"Operator {operator} not supported!")

            operator_func = MATH_SOLVERS[operator]

            logger.info(f"Executing operator: {operator}")
            operation_result = operator_func(operand1, operand2)

            parameters_str_before = parameters_str[:span_start]
            parameters_str_after = parameters_str[span_end:]

            parameters_str = parameters_str_before + str(operation_result) + parameters_str_after

        print(f"Parameters after math interpretation: {parameters_str}")
        
    return parameters_str

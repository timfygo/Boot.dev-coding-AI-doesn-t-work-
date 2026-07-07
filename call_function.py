import json
from google import types
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.run_python_file import run_python_file
from functions.write_file import write_file
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file

from collections.abc import Callable

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
        ],
)

def call_function(
        tool_call: types.FunctionCall, verbose: bool = False
        ) -> types.Content:

    function_map: dict[str, Callable[..., str]] = {
            "get_file_content": get_file_content,
            "get_files_info": get_files_info,
            "run_python_file": run_python_file,
            "write_file": write_file,
            }
    function_name = tool_call.name
    function_args = dict(tool_call.args or {})
    output_dict =  {
                    "role": "tool",
                    "tool_call_id": None,
                    "content": None,
                     }


    if verbose:
        print(f"Calling function: {tool_call.name}({tool_call.args})")
        if function_name not in function_map:
            output_dict["content"] = f"Error: Unknown function: {function_name}"
            return output_dict
    else:
        print(f" - Calling function: {tool_call.name}")
    function_args["working_directory"] = "./calculator"
    tool_output = function_map[function_name]("./calculator", **tool_call.args)
    output_dict["content"] = tool_output
    return output_dict

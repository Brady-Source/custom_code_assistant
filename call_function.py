import json
from collections.abc import Callable

from functions.get_files_info import  get_files_info, schema_get_files_info
from functions.get_file_content import get_file_content, schema_get_file_content
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_file import write_file, schema_write_file

# Defining the avaliable functions in functions/get_files_info.py
available_functions = [
    schema_get_files_info,
    schema_get_file_content,
    schema_run_python_file,
    schema_write_file,
]

function_map: dict[str, Callable[...,str]] = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "run_python_file": run_python_file,
    "write_file": write_file,
}

# Yeah, I know a function used to call another function. Funcception! ("That would be a banger 80s disco movie")
def call_function(tool_call, verbose: bool = False) -> dict:
    function_name = tool_call.function.name
    function_args = json.loads(tool_call.function.arguments or "{}")
    id = tool_call.id
    if verbose:
        print(f" - Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")
    if function_name not in function_map:
        result_obj = {
            "role": "tool",
            "tool_call_id": id,
            "content": f"Error: Unknown function: {function_name}",
        }
        return result_obj
    else:
        function_args["working_directory"] = "./calculator"
        result = function_map[function_name](**function_args)
        result_json = json.dumps(result)
        result_obj = {
            "role": "tool",
            "tool_call_id": id,
            "content": result_json,
        }
        return result_obj
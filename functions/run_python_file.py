import os
import subprocess

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:

        # Combine the input name and directory to create a relative path to the root folder.
        target_file_path = os.path.abspath(os.path.join(working_directory, file_path))
        absolute_working_dir = os.path.abspath(working_directory)
        valid_path = os.path.commonpath([absolute_working_dir, target_file_path]) == absolute_working_dir
        
        # Checking the file and filepath validity
        if not valid_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        elif not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        elif file_path[-3:] != ".py":
            return f'Error: "{file_path}" is not a Python file'
        
        # Creating the subprocess to run the scripts and return outputs or errors.
        command: list = ["python", target_file_path]
        if args:
            command.extend(args)
        report = subprocess.run(
            command,
            cwd = absolute_working_dir,
            capture_output = True,
            text = True,
            timeout = 30,
        )
        
        # Formatting the command subprocess report
        if report.returncode != 0:
            cmd_report_err = f"Process exited with code {report.returncode}\nSTDERR: {report.stderr}"
            return cmd_report_err
        elif not report.stdout and not report.stderr:
            return "No output produced"
        else:
            cmd_report = f"STDOUT: {report.stdout}\nSTDERR: {report.stderr}"
            return cmd_report
        
        # Initial Error handling
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes the file designated in the file_path. Use this any time user asks to run a file",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Gets the file path to pass to the function",
                },
                "args": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of command-line arguments to pass to the script"
                },
            },
            "required": ["file_path"]
        },
    },
}
import subprocess
import os
from google import genai
from google import types

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))

        if os.path.commonpath([abs_working_dir, abs_file_path]) != abs_working_dir: # Stops AI from running rampant on your PC DO NOT DELETE!!!1!111!!11111!!
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(abs_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if abs_file_path[-3:] != ".py":
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", abs_file_path]
        if args:
            command.extend(args)
        CompletedProcess = subprocess.run(
                command,
                cwd=abs_working_dir,
                capture_output=True,
                text=True,
                timeout=30,
                )
        output = ""
        if CompletedProcess.returncode != 0:
            output += f"Process exited with code {CompletedProcess.returncode}\n"
        if CompletedProcess.stdout and CompletedProcess.stderr == None:
            output += "No output produced"
        elif CompletedProcess.stdout:
            output += f"STDOUT: {CompletedProcess.stdout}\n"
        elif CompletedProcess.stderr:
            output += f"STDERR: {CompletedProcess.stderr}\n"
        return output
            
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file at the given path, relative to the working directory, and returns its stdout and stderr output.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional list of command-line arguments to pass to the script",
            ),
        },
    ),
)

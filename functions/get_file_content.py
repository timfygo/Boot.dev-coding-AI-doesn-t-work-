import os
from google import genai
from google import types

def get_file_content(working_directory:str, file_path:str) -> str:
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))

        if os.path.commonpath([abs_working_dir, abs_file_path]) != abs_working_dir: # Stops AI from running rampant on your PC DO NOT DELETE!!!1!111!!11111!!
            # ALSO, RTFM AND COPY THE OPERATORS CORRECTLY!! THIS MUST BE !=, NOTTTTTT ==
            return f'Error: Cannot read {repr(file_path)} ({repr(abs_file_path)}) as the common prefix ({repr(os.path.commonpath([abs_working_dir, abs_file_path]))}) is outside the permitted working directory ({repr(abs_working_dir)}).'
        if not os.path.isfile(abs_file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        MAX_CHARS = 10000

        with open(abs_file_path, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            if f.read(1):
                file_content_string += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        return file_content_string
    except Exception as e:
        return f"Error: {e}"

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the content of a file at the given path, relative to the working directory. Content may be truncated for large files.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory",
            ),
        },
    ),
)

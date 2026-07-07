import sys
import argparse
import os
from call_function import available_functions
from call_function import call_function
from dotenv import load_dotenv
from google import genai
from google import types
from prompts import system_prompt

api_key = "3.1415pi"
client = genai.Client(api_key=api_key)
load_dotenv()

# The arguments match the guide exactly, but are intercepted by our local google.py
parser =argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User propmt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
messages: list[types.Content] = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

def generate_content(client, messages: list, verbose: bool) -> str | None:
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        tools=available_functions,
    )
    if not response.usage_metadata:
        raise RuntimeError("API response appears to be malformed")

    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:",response.usage_metadata.candidates_token_count)
    messages.append(types.Content(role="model", parts=[types.Part(text=response.text)]))

    if not response.function_calls:
        return response.text

    for tool_call in response.function_calls:
        result_message = call_function(tool_call, verbose)
        if not result_message.get("content"):
            raise RuntimeError(f"Empty function response for {tool_call.function.name}")
        if verbose:
            print(f"-> {result_message['content']}")
        messages.append(result_message)

    return None

def main():
    for _ in range(20):
        try:
            final_response = generate_content(client, messages, args.verbose)
            if final_response:
                print("Final response:")
                print(final_response)
                return
        except Exception as e:
            print(f"Error in generate_content: {e}")

    print(f"Maximum iterations ({20}) reached")
    sys.exit(1)
main()

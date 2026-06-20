import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions, call_function


def print_reponse(response: types.GenerateContentResponse, user_prompt, verbose: bool):
    if verbose:
        print("User prompt: ", user_prompt)
        print("Prompt tokens: ", response.usage_metadata.prompt_token_count)
        print("Response tokens: ", response.usage_metadata.candidates_token_count)

    if not response.function_calls:
        print("Response: ", response.text)
        return

    function_response: list[types.Part] = []
    for function_call in response.function_calls:
        result = call_function(function_call, verbose)

        if (
            not result.parts
            or not result.parts[0].function_response
            or not result.parts[0].function_response.response
        ):
            raise RuntimeError(f"Empty function response for {function_call.name}")

        if verbose:
            print(f"-> {result.parts[0].function_response.response}")
        function_response.append(result.parts[0])

def generate_content(
    client: genai.Client, messages: list[types.Content]
) -> types.GenerateContentResponse:
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt, tools=[available_functions], temperature=0
        ),
    )
    return response


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose ouput")
    args = parser.parse_args()

    user_prompt = args.user_prompt
    verbose = args.verbose

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not found")

    client = genai.Client(api_key=api_key)
    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)])
    ]

    try:
        response = generate_content(client, messages)
    except Exception as e:
        print(f"Error: Google gemini error: {e}")

    if response == None:
        raise RuntimeError("Failed to get the response.")

    if response.usage_metadata == None:
        raise RuntimeError("Usage metadata not found")

    print_reponse(response, user_prompt, verbose)


if __name__ == "__main__":
    main()

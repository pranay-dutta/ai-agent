import os
import argparse
from dotenv import load_dotenv
from google import genai


def print_reponse(response, user_prompt):
    print("User prompt: ", user_prompt)
    print("Prompt tokens: ", response.usage_metadata.prompt_token_count)
    print("Response tokens: ", response.usage_metadata.candidates_token_count)
    print("Reponse: ", response.text)

def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument('user_prompt', type=str, help="User prompt")
    args = parser.parse_args()
    user_prompt = args.user_prompt

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not found")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_prompt
    )

    if response == None:
        raise RuntimeError("Failed to get the response.")
    
    if response.usage_metadata == None:
        raise RuntimeError("Usage metadata not found")

    print_reponse(response, user_prompt)


if __name__ == "__main__":
    main()

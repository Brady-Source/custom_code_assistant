
import os
import sys
from dotenv import load_dotenv
from openai import OpenAI
import argparse
import json

from prompts import system_prompt
from call_function import available_functions, call_function

# Loading our env variables and establishing the link to the API key
load_dotenv()
api_key = os.environ.get("OPENROUTER_API_KEY")
if api_key == None:
    raise RuntimeError("Check API Key, Nothing was found.")

# Setting API url to OpenRouter.
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)

# Our Chatbot selection, message instruction, and data.
def chat():
    # PARSER - Adding an argument option for addition message data, of which will be declared later in args.verbose.
    parser = argparse.ArgumentParser(description="Chatbot") 
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()

    # Standard OpenAI semantics for LLM communications: Messangers role, Instructions, Content, ...ect
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]

    for _ in range(20):
        # Setting Openrouter tier, message, and model tuning.
        response = client.chat.completions.create(
            model="openrouter/free", # Selecting the free tier models on Open Routers platform.
            messages=messages,
            temperature=0,
            tools=available_functions,
        )
    
        # Checking if function tools are called, if so completing tool tasks before passing to the LLM.
        message=response.choices[0].message
        # Giving the model context on previous message by appending the last output to messages.
        messages.append(message)
        
        if message.tool_calls:
            for tool_call in message.tool_calls:
                result_message = call_function(tool_call, args.verbose)
                messages.append(result_message) 
                if not result_message:
                    raise Exception("Error: The message content is empty.")
                if args.verbose: # Return LLM query data prior to the LLM response.
                    print(f"-> {result_message['content']}")
                else:
                    print(result_message)
        else:
            if args.verbose: # Return LLM query data prior to the LLM response.
                print(f"User prompt: {args.user_prompt}\nPrompt tokens: {response.usage.prompt_tokens}\nResponse tokens: {response.usage.completion_tokens}\nResponse: {message.content}")
                return
            else: # Just resturns the LLM response if --verbose is NOT called.
                print(f"Response:\n{response.choices[0].message.content}")
                return
    else:
        print("Error: All itterations completed with no final response.")
        sys.exit(1)

def main():
    chat()


if __name__ == "__main__":
    main()

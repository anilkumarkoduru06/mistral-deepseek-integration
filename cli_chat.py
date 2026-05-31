import os
import sys
import logging
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    print("Error: DEEPSEEK_API_KEY not found in .env file")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    filename='app.log',
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Initialize DeepSeek client (OpenAI-compatible)
client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com/v1"
)
MODEL = "deepseek-chat"

def get_ai_response(user_prompt, output_format="plain"):
    format_instruction = ""
    if output_format == "bullets":
        format_instruction = "\nPlease answer using bullet points (each line starting with -)."
    elif output_format == "numbers":
        format_instruction = "\nPlease answer using a numbered list (1., 2., 3., ...)."
    
    full_prompt = user_prompt + format_instruction
    
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": full_prompt}],
            timeout=30
        )
        return response.choices[0].message.content
    except Exception as e:
        logging.error(f"API call failed: {str(e)}")
        print(f"\n⚠️ Error: {str(e)}. Check 'app.log' for details.")
        return None

def cli_chat():
    print("\n🤖 DeepSeek AI Chat (CLI)")
    print("Type 'exit' to quit, 'format' to change response style.\n")
    current_format = "plain"
    
    while True:
        user_input = input(f"[{current_format}] You: ").strip()
        if user_input.lower() == 'exit':
            print("Goodbye!")
            break
        elif user_input.lower() == 'format':
            print("Choose format: plain / bullets / numbers")
            new_fmt = input("> ").strip().lower()
            if new_fmt in ['plain', 'bullets', 'numbers']:
                current_format = new_fmt
                print(f"Format changed to {current_format}")
            else:
                print("Invalid format. Keeping current.")
            continue
        
        if not user_input:
            continue
        
        print("AI is thinking...", end="", flush=True)
        response = get_ai_response(user_input, current_format)
        print("\r" + " " * 20 + "\r", end="")
        if response:
            print(f"AI: {response}\n")
        else:
            print("AI: Sorry, I encountered an error. Please try again.\n")

if __name__ == "__main__":
    cli_chat()
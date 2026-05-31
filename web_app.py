import os
import logging
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    raise RuntimeError("DEEPSEEK_API_KEY missing")

logging.basicConfig(filename='app.log', level=logging.ERROR,
                    format='%(asctime)s - %(levelname)s - %(message)s')

client = OpenAI(api_key=API_KEY, base_url="https://api.deepseek.com/v1")
MODEL = "deepseek-chat"

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'No message provided'}), 400
        
        user_message = data['message'].strip()
        output_format = data.get('format', 'plain')
        
        if not user_message:
            return jsonify({'error': 'Empty message'}), 400
        
        format_instruction = ""
        if output_format == "bullets":
            format_instruction = "\nPlease answer using bullet points (each line starting with -)."
        elif output_format == "numbers":
            format_instruction = "\nPlease answer using a numbered list (1., 2., 3., ...)."
        
        full_prompt = user_message + format_instruction
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": full_prompt}],
            timeout=30
        )
        answer = response.choices[0].message.content
        return jsonify({'response': answer})
    
    except Exception as e:
        logging.error(f"Chat error: {str(e)}", exc_info=True)
        return jsonify({'error': f'AI service error: {str(e)}'}), 500

@app.route('/ping')
def ping():
    return jsonify({'status': 'alive'})

if __name__ == '__main__':
    print("Starting Flask server on http://127.0.0.1:5000")
    app.run(debug=True, port=5000, use_reloader=False)
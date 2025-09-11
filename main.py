import os
from flask import Flask, jsonify, render_template, request, Response
import openai
from dotenv import load_dotenv  # <-- Add this line

load_dotenv()  # <-- Load .env before reading env vars

app = Flask(__name__)

# Read OpenAI API key from environment variable
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY environment variable not set.")

client = openai.OpenAI(api_key=OPENAI_API_KEY)

@app.route('/')
def home():
    return render_template('homepage.html') 

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_query = data.get('prompt', '')
    conversation = data.get('conversation', [])
    if not conversation:
        system_prompt = (
            "You are an assistant, which has only one task: to get a topic and create a roadmap for learning it.\n"
            "The roadmap should be in a markdown format, with the following structure:\n"
            "# Topic Title\n"
            "## Introduction\n"
            "- Brief overview of the topic.\n"
            "## Prerequisites\n"
            "- List of necessary prerequisites.\n"
            "## Learning Path\n"
            "- Step-by-step learning path with resources.\n"
            "## Practice\n"
            "- Suggested exercises or projects to practice.\n"
            "## Additional Resources\n"
            "- Links to books, articles, or courses for further learning.\n"
            "**Important:** Ensure the roadmap is clear, concise, and easy to follow."
        )
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ]
    else:
        messages = []
        system_prompt = (
            "You are an assistant, which has only one task: to get a topic and create a roadmap for learning it.\n"
            "The roadmap should be in a markdown format, with the following structure:\n"
            "# Topic Title\n"
            "## Introduction\n"
            "- Brief overview of the topic.\n"
            "## Prerequisites\n"
            "- List of necessary prerequisites.\n"
            "## Learning Path\n"
            "- Step-by-step learning path with resources.\n"
            "## Practice\n"
            "- Suggested exercises or projects to practice.\n"
            "## Additional Resources\n"
            "- Links to books, articles, or courses for further learning.\n"
            "**Important:** Ensure the roadmap is clear, concise, and easy to follow."
        )
        messages.append({"role": "system", "content": system_prompt})
        for msg in conversation:
            messages.append(msg)
        messages.append({"role": "user", "content": user_query})

    if not user_query:
        return jsonify({'reply': 'No prompt provided.'}), 400

    def generate():
        try:
            stream = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=1000,
                temperature=0.7,
                stream=True
            )
            for chunk in stream:
                if hasattr(chunk.choices[0].delta, "content"):
                    content = chunk.choices[0].delta.content
                    if content:
                        yield content
        except Exception as e:
            yield f"\nError: {str(e)}"

    return Response(generate(), mimetype='text/plain')

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

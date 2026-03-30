from flask import Flask, request, jsonify
from flask_cors import CORS
from groq import Groq
from youtube_transcript_api import YouTubeTranscriptApi
import fitz
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

app = Flask(__name__)
CORS(app, origins="http://localhost:3000")

def get_summary(prompt):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",  
        messages=[  
            {"role": "system", "content": "You are a helpful assistant that summarizes content"},
            {"role": "user", "content": prompt},
        ],
        max_tokens=300
    )
    return response.choices[0].message.content



@app.route('/summarize/text', methods=['POST'])
def summarize_text():
    data = request.get_json()
    text = data['text']
    prompt = f"Summarize the following text:\n{text}"
    summary = get_summary(prompt)
    return jsonify({'summary': summary})


@app.route('/summarize/pdf', methods=['POST'])
def summarize_pdf():
    file = request.files['file']
    doc = fitz.open(stream=file.read(), filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    prompt = f"Summarize the following pdf content:\n{text}"
    summary = get_summary(prompt)
    return jsonify({"summary": summary})



from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound

@app.route('/summarize/youtube', methods=['POST'])
def summarize_youtube():
    data = request.get_json()
    url = data.get('url', '').strip()

    if not url or "v=" not in url:
        return jsonify({"error": "Invalid YouTube URL"}), 400

    # Safely extract video ID
    video_id = url.split("v=")[-1].split("&")[0]

    try:
        # Try to get transcript
        if hasattr(YouTubeTranscriptApi, "get_transcript"):
            transcript = YouTubeTranscriptApi.get_transcript(video_id)
        else:
            return jsonify({"error": "Please upgrade youtube-transcript-api"}), 500

        text = " ".join(t['text'] for t in transcript)

        # Call Groq summarizer
        try:
            summary = get_summary(f"Summarize this YouTube video transcript:\n{text}")
        except Exception as g:
            return jsonify({"error": f"Groq API failed: {str(g)}"}), 500

        return jsonify({"summary": summary})

    except TranscriptsDisabled:
        return jsonify({"error": "Transcripts are disabled for this video"}), 404
    except NoTranscriptFound:
        return jsonify({"error": "No transcript found for this video"}), 404
    except Exception as e:
        return jsonify({"error": f"Unexpected error: {str(e)}"}), 500


if __name__ == '__main__':
    app.run(debug=True)
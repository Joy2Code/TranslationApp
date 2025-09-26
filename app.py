import os
from flask import Flask, request, render_template, send_file
from flask import send_from_directory
from docx import Document
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("Missing OPENAI_API_KEY in environment variables.")

client = OpenAI(api_key=api_key)

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def upload_file():
    print(' Started TranslationApp V2.')
    print("📥 Received request:", request.method)

    if request.method == "POST":
        file = request.files["docx_file"]
        if file and file.filename.endswith(".docx"):
            filepath = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(filepath)
            print(f"✅ File saved to: {filepath}")


            # Extract text
            document = Document(filepath)
            textContent = "\n\n".join([para.text for para in document.paragraphs if para.text.strip()])
            print("📚 Document loaded successfully")


            # Prompt
            prompt_init = (
                "Remember these instructions for Mandarin translation: "
                "For the text input, separate the output into paragraphs and use blank line as separator of paragraphs. "
                "Alternate English text with a Mandarin translation. "
                "For bible verses, do not translate, but pull the text "
                "use Chinese Union Version Modern Punctuation (Traditional) in the Mandarin translation: "
            )

            # Send to AI OpenAI 
            print("🤖 Sending content to OpenAI...")
            completion = client.chat.completions.create(
                model="gpt-4",    #gpt-4  for testing;    # gpt-5 for translation
                messages=[
                    {"role": "system", "content": "You are a helpful assistant, and a faithful Christian."},
                    {"role": "user", "content": prompt_init + "\n\n" + textContent}
                ]
            )
            response_text = completion.choices[0].message.content
            print("✅ Translation received from OpenAI")

            # Save output
            output_filename = file.filename.replace(".docx", "_translated.txt")
            output_path = os.path.join(OUTPUT_FOLDER, output_filename)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(response_text)
            print(f"💾 Output saved to: {output_path}")

            #return send_file(output_path, as_attachment=True)
            print(f"🎯 Rendering download page for: {output_filename}")
            return render_template("download.html", filename=output_filename)

    return render_template("upload.html")

# ✅ Route to serve the file
@app.route("/download/<filename>")
def download_file(filename):
    return send_from_directory(OUTPUT_FOLDER, filename, as_attachment=True)

if __name__ == "__main__":
    print("🚀 Flask app is starting... V3.1 ")
    #app.run(debug=True)
    # port = int(os.environ.get("PORT", 10000))
    # app.run(host="0.0.0.0", port=port, debug=True)

    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)), debug=True)

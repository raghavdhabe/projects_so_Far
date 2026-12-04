from flask import Flask, request, jsonify, render_template
import os
from retrieval.rag_pipeline import ask_rag_pipeline, uploadPdf
from flask_cors import CORS
app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "papers")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload_pdf():
    print("UPLOAD HIT")
    if "pdf" not in request.files:
        return jsonify({"error": "No file"}), 400

    file = request.files["pdf"]

    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    save_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(save_path)

    uploadPdf(save_path)

    return jsonify({
        "message": "uploaded",
        "filename": file.filename
    })


@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_msg = data.get("message", "")
    bot_reply = ask_rag_pipeline(user_msg)
    return jsonify({"reply": bot_reply})

if __name__ == "__main__":
    app.run(debug=True)
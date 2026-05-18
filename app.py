
from flask import Flask, render_template, request
import os
from werkzeug.utils import secure_filename
import pytesseract
from PIL import Image

# IMPORTANT: Set your Tesseract path (Windows default)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'

cyberbullying_keywords = [
    "hate", "stupid", "idiot", "loser", "ugly", "dumb",
    "kill yourself", "worthless", "fool", "shame on you"
]

def predict_text(text):
    text_lower = text.lower()
    for word in cyberbullying_keywords:
        if word in text_lower:
            return "🚨 Cyberbullying Detected ❌"
    return "✅ No Cyberbullying Detected"

def predict_image(filepath):
    try:
        img = Image.open(filepath)
        extracted_text = pytesseract.image_to_string(img)
        return predict_text(extracted_text)
    except Exception as e:
        return "⚠ OCR Processing Failed. Check Tesseract Installation."

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    preview = None

    if request.method == "POST":

        text_input = request.form.get("text_input")
        if text_input:
            result = predict_text(text_input)

        if 'image_input' in request.files:
            file = request.files['image_input']
            if file.filename != "":
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                preview = filepath
                result = predict_image(filepath)

    return render_template("index.html", result=result, preview=preview)

if __name__ == "__main__":
    app.run(debug=True)

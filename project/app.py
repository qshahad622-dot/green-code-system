from flask import Flask, request, jsonify, render_template, send_file
import requests
import pdfplumber
import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)

OPENAI_API_KEY = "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"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 🧹 تنظيف
def clean(data):
    return {k: str(v).strip() for k, v in data.items()}

# 🤖 AI تحليل (كما هو بالأساس)
def ai_analysis(text):

    prompt = f"""
أنت نظام حكومي لتحليل البيانات.

حلل التالي:
{text}

أعطني:
- تحليل
- مشاكل
- حلول
- توصيات
- تقييم من 100
"""

    r = requests.post(
        "https://api.openai.com/v1/responses",
        headers={
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "gpt-4o-mini",
            "input": prompt
        }
    )

    data = r.json()

    return data["output"][0]["content"][0]["text"]

# 📄 PDF استخراج
def extract_pdf(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

# 🏠 الصفحة
@app.route("/")
def home():
    return render_template("index.html")

# 📊 تحليل + Stats ديناميكية
@app.route("/analyze", methods=["POST"])
def analyze():

    data = clean(request.json)
    text = str(data)

    result = ai_analysis(text)

    # 📌 حسابات ذكية (ديناميكية)
    severity = min((len(data.get("description","")) * 2 + len(text)) % 100, 100)

    cases = 1 if data.get("description") else 0

    if severity > 70:
        ai_level = "High AI Analysis"
    elif severity > 40:
        ai_level = "Medium AI Analysis"
    else:
        ai_level = "Low AI Analysis"

    return jsonify({
        "analysis": result,
        "chart": {
            "severity": severity,
            "solution": 100 - severity
        },
        "stats": {
            "cases": cases,
            "severity": severity,
            "ai": ai_level
        }
    })

# 📤 رفع PDF
@app.route("/upload_pdf", methods=["POST"])
def upload_pdf():

    file = request.files["file"]
    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)

    text = extract_pdf(path)
    result = ai_analysis(text)

    return jsonify({"analysis": result})

# 📄 PDF تقرير
@app.route("/generate_pdf", methods=["POST"])
def generate_pdf():

    data = request.json["text"]

    file_path = "report.pdf"
    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()

    content = []
    content.append(Paragraph("AI Government Report", styles["Title"]))
    content.append(Spacer(1, 12))
    content.append(Paragraph(data, styles["Normal"]))

    doc.build(content)

    return send_file(file_path, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
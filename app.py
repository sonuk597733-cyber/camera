# app.py
from flask import Flask, render_template, request, jsonify
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np
import easyocr
import os, time, threading
from untils import parse_text, calculate_risk

app = Flask(__name__)

# ---------- OCR Reader ----------
reader = easyocr.Reader(['en'])  # CPU mode

CAPTURE_FOLDER = "static/captured_reports"
os.makedirs(CAPTURE_FOLDER, exist_ok=True)

# ---------- History ----------
history_camera = []
history_manual = []
history_file = []

# ---------- Dashboard ----------
@app.route("/")
def dashboard():
    return render_template("dashboard.html",
                           history_camera=history_camera,
                           history_manual=history_manual,
                           history_file=history_file)

# ---------- Camera Capture ----------
@app.route("/capture", methods=["POST"])
def capture():
    if 'image' not in request.files:
        return jsonify({"error": "No image received"})

    file = request.files["image"]
    filename = "capture_latest.jpg"
    img_path = os.path.join(CAPTURE_FOLDER, filename)

    # Purani capture delete
    if os.path.exists(img_path):
        os.remove(img_path)

    file.save(img_path)

    # 5-second safety timer (optional auto-clear)
    def auto_clear():
        time.sleep(5)
        # Agar 5 sec ke baad image exist kare aur process ho gaya → kuch nahi karna
    threading.Thread(target=auto_clear).start()

    # ---------- OCR Processing ----------
    try:
        img = Image.open(img_path)
        img = img.resize((img.width*2, img.height*2))
        gray = img.convert("L")
        gray = ImageEnhance.Contrast(gray).enhance(3)
        gray = ImageEnhance.Brightness(gray).enhance(1.5)
        gray = gray.filter(ImageFilter.SHARPEN)
        np_img = np.array(gray)
        text = reader.readtext(np_img, detail=0)
        text = "\n".join(text)
        print("=== Camera OCR Text ===")
        print(text)
    except Exception as e:
        print("OCR Error:", e)
        text = ""

    # ---------- Parse & Risk ----------
    details = parse_text(text)
    if all(v in [None, False] for v in details.values()):
        risk_percent = 0
        risk_category = "Low"
        details_percent = 0
        short_details = ""
    else:
        risk_percent, risk_category, details_percent = calculate_risk(details)
        short_details = ", ".join(f"{k}-{v}" for k,v in details.items() if v not in [None, False])

    history_camera.append({"time": time.strftime("%H:%M:%S"), "risk": risk_percent})
    if len(history_camera) > 10: history_camera.pop(0)

    return jsonify({
        "risk_percent": risk_percent,
        "risk_category": risk_category,
        "details_percent": details_percent,
        "short_details": short_details,
        "image_path": f"{CAPTURE_FOLDER}/{filename}",
        "history": history_camera
    })

# ---------- Manual Input ----------
@app.route("/manual_input", methods=["POST"])
def manual_input():
    data = request.json
    details = {
        "age": int(data.get("age") or 0) or None,
        "bp": int(data.get("bp") or 0) or None,
        "cholesterol": int(data.get("cholesterol") or 0) or None,
        "hdl": int(data.get("hdl") or 0) or None,
        "ldl": int(data.get("ldl") or 0) or None,
        "triglycerides": int(data.get("triglycerides") or 0) or None,
        "pulse": int(data.get("pulse") or 0) or None,
        "smoking": data.get("smoking")=="yes",
        "diabetes": data.get("diabetes")=="yes",
        "family_history": data.get("family_history")=="yes"
    }

    risk_percent, risk_category, details_percent = calculate_risk(details)
    short_details = ", ".join(f"{k}-{v}" for k,v in details.items() if v not in [None, False])

    history_manual.append({"time": time.strftime("%H:%M:%S"), "risk": risk_percent})
    if len(history_manual) > 10: history_manual.pop(0)

    return jsonify({
        "risk_percent": risk_percent,
        "risk_category": risk_category,
        "details_percent": details_percent,
        "short_details": short_details,
        "history": history_manual
    })

# ---------- File Upload ----------
@app.route("/upload_file", methods=["POST"])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"})
    file = request.files["file"]

    # Delete old files
    for f in os.listdir(CAPTURE_FOLDER):
        os.remove(os.path.join(CAPTURE_FOLDER, f))

    filename = "uploaded_report.jpg"
    filepath = os.path.join(CAPTURE_FOLDER, filename)
    file.save(filepath)

    # OCR Processing
    try:
        img = Image.open(filepath)
        img = img.resize((img.width*2, img.height*2))
        gray = img.convert("L")
        gray = ImageEnhance.Contrast(gray).enhance(3)
        gray = ImageEnhance.Brightness(gray).enhance(1.5)
        gray = gray.filter(ImageFilter.SHARPEN)
        np_img = np.array(gray)
        text = reader.readtext(np_img, detail=0)
        text = "\n".join(text)
        print("=== File OCR Text ===")
        print(text)
    except Exception as e:
        print("OCR Error:", e)
        text = ""

    # Parse & Risk
    details = parse_text(text)
    if all(v in [None, False] for v in details.values()):
        risk_percent = 0
        risk_category = "Low"
        details_percent = 0
        short_details = ""
    else:
        risk_percent, risk_category, details_percent = calculate_risk(details)
        short_details = ", ".join(f"{k}-{v}" for k,v in details.items() if v not in [None, False])

    history_file.append({"time": time.strftime("%H:%M:%S"), "risk": risk_percent})
    if len(history_file) > 10: history_file.pop(0)

    return jsonify({
        "risk_percent": risk_percent,
        "risk_category": risk_category,
        "details_percent": details_percent,
        "short_details": short_details,
        "image_path": f"{CAPTURE_FOLDER}/{filename}",
        "history": history_file
    })

# ---------- Retake / Reset ----------
@app.route("/retake", methods=["POST"])
def retake():
    # Delete latest capture
    latest_capture = os.path.join(CAPTURE_FOLDER, "capture_latest.jpg")
    if os.path.exists(latest_capture):
        os.remove(latest_capture)

    # Clear camera history
    history_camera.clear()

    return jsonify({"status": "ok"})

# ---------- Run Server ----------
if __name__ == "__main__":
    print("Starting AI OCR Flask server...")
    app.run(debug=True,
            host="0.0.0.0", port=5000)
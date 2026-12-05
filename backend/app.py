import os, json, sqlite3, uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError
from flask import Flask, jsonify, request, send_from_directory, session
from flask_cors import CORS
from auth import auth, init_users_db

BASE = Path(__file__).resolve().parent
UPLOADS = BASE / "uploads"
MODELS = BASE / "models"
DB_PATH = BASE / "scans.db"
MODEL_PATH = MODELS / "disease_model.keras"
CLASSES_PATH = MODELS / "class_names.json"
MAX_BYTES = 8 * 1024 * 1024
ALLOWED = {"jpg", "jpeg", "png", "webp"}

app = Flask(__name__)
SECRET_KEY_PATH = BASE / ".flask_secret_key"

if not SECRET_KEY_PATH.exists():
    SECRET_KEY_PATH.write_text(os.urandom(32).hex())

app.secret_key = os.environ.get("FLASK_SECRET_KEY") or SECRET_KEY_PATH.read_text().strip()

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False
)
app.config["MAX_CONTENT_LENGTH"] = MAX_BYTES
frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
CORS(app, origins=[frontend_origin, "http://127.0.0.1:5173"], supports_credentials=True)
app.register_blueprint(auth)

_model = None
_class_names = None

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS scans (
            id TEXT PRIMARY KEY, filename TEXT NOT NULL, result TEXT,
            confidence REAL, status TEXT NOT NULL, created_at TEXT NOT NULL
        )""")

def load_model():
    global _model, _class_names
    if _model is not None:
        return _model, _class_names
    if not MODEL_PATH.exists() or not CLASSES_PATH.exists():
        return None, None
    try:
        import tensorflow as tf
        _model = tf.keras.models.load_model(MODEL_PATH)
        _class_names = json.loads(CLASSES_PATH.read_text(encoding="utf-8"))
        return _model, _class_names
    except Exception as exc:
        app.logger.exception("Could not load trained model: %s", exc)
        return None, None

def predict(image_path):
    model, names = load_model()
    if model is None:
        return None
    image = Image.open(image_path).convert("RGB").resize((224, 224))
    arr = np.asarray(image, dtype=np.float32)
    probabilities = model.predict(np.expand_dims(arr, 0), verbose=0)[0]
    idx = int(np.argmax(probabilities))
    return {"label": names[idx], "confidence": round(float(probabilities[idx]), 4)}

@app.get("/api/health")

def get_recommendations(label):
    disease = label.lower().replace("_", " ").replace("-", " ")

    # Healthy crop
    if "healthy" in disease:
        return {
            "condition": "Healthy",
            "symptoms": "No disease detected by the AI model.",
            "treatment": [
                "Continue regular crop monitoring.",
                "Maintain proper irrigation and field hygiene."
            ],
            "fertilizer": [
                "Use a soil-test-based balanced fertilizer.",
                "Maintain suitable soil nutrients.",
                "Avoid unnecessary fertilizer applications."
            ],
            "prevention": [
                "Inspect leaves regularly.",
                "Use healthy seeds and seedlings.",
                "Maintain proper spacing."
            ]
        }

    # Bacterial spot
    if "bacterial spot" in disease:
        return {
            "condition": "Bacterial Spot",
            "symptoms": "Dark spots may appear on leaves and other plant parts.",
            "treatment": [
                "Remove badly affected plant material where appropriate.",
                "Avoid overhead watering.",
                "Avoid working with plants when leaves are wet.",
                "Follow local agricultural extension guidance."
            ],
            "fertilizer": [
                "Use soil-test-based balanced nutrition.",
                "Avoid excessive nitrogen fertilizer.",
                "Fertilizer does not cure bacterial infection."
            ],
            "prevention": [
                "Use healthy seeds and seedlings.",
                "Practice crop rotation.",
                "Clean tools and maintain field hygiene."
            ]
        }

    # Early blight
    if "early blight" in disease:
        return {
            "condition": "Early Blight",
            "symptoms": "Brown leaf spots, sometimes with concentric ring patterns.",
            "treatment": [
                "Remove severely affected leaves where appropriate.",
                "Improve air circulation between plants.",
                "Avoid wetting foliage during irrigation.",
                "Seek local agricultural advice for disease control."
            ],
            "fertilizer": [
                "Maintain balanced soil nutrition.",
                "Correct nutrient deficiencies based on soil testing.",
                "Avoid excessive nitrogen."
            ],
            "prevention": [
                "Practice crop rotation.",
                "Remove infected crop debris.",
                "Maintain suitable plant spacing."
            ]
        }

    # Late blight
    if "late blight" in disease:
        return {
            "condition": "Late Blight",
            "symptoms": "Dark, spreading leaf lesions may develop, especially in humid conditions.",
            "treatment": [
                "Remove severely affected plant material where appropriate.",
                "Avoid overhead irrigation.",
                "Seek prompt local agricultural guidance.",
                "Do not rely on fertilizer to control this disease."
            ],
            "fertilizer": [
                "Use balanced fertilizer based on soil testing.",
                "Avoid excessive nitrogen.",
                "Maintain appropriate plant nutrition."
            ],
            "prevention": [
                "Monitor crops during cool, wet weather.",
                "Maintain good air circulation.",
                "Remove infected crop debris."
            ]
        }

    # Yellow leaf curl virus
    if "yellow leaf curl" in disease:
        return {
            "condition": "Yellow Leaf Curl Virus",
            "symptoms": "Yellowing, leaf curling and reduced plant growth may occur.",
            "treatment": [
                "There is no fertilizer cure for viral infection.",
                "Seek local advice about managing infected plants.",
                "Monitor whitefly populations using integrated pest management."
            ],
            "fertilizer": [
                "Use soil-test-based balanced nutrition.",
                "Correct confirmed nutrient deficiencies.",
                "Avoid excessive fertilizer application."
            ],
            "prevention": [
                "Use resistant varieties where available.",
                "Monitor and manage whiteflies.",
                "Remove infected plant material according to local guidance."
            ]
        }

    # Mosaic virus
    if "mosaic virus" in disease:
        return {
            "condition": "Mosaic Virus",
            "symptoms": "Mottled light and dark green patterns may appear on leaves.",
            "treatment": [
                "There is no direct fertilizer cure for viral infection.",
                "Seek local agricultural guidance for infected plants.",
                "Avoid handling healthy plants after infected plants without cleaning hands and tools."
            ],
            "fertilizer": [
                "Maintain balanced nutrition using soil-test results.",
                "Do not apply extra fertilizer as a virus treatment."
            ],
            "prevention": [
                "Use healthy planting material.",
                "Control weeds that may host plant viruses.",
                "Clean tools between plants."
            ]
        }

    # General fallback for other detected classes
    return {
        "condition": label,
        "symptoms": "The AI detected a possible crop health problem. Confirm the condition before treatment.",
        "treatment": [
            "Inspect the plant and surrounding crops.",
            "Seek confirmation from a local agricultural expert.",
            "Follow crop-specific integrated pest management guidance."
        ],
        "fertilizer": [
            "Use a soil-test-based balanced fertilizer.",
            "Correct only confirmed nutrient deficiencies.",
            "Fertilizer alone does not cure plant disease."
        ],
        "prevention": [
            "Maintain field hygiene.",
            "Use healthy planting material.",
            "Monitor plants regularly."
        ]
    }

def health():
    ready = MODEL_PATH.exists() and CLASSES_PATH.exists()
    return jsonify({
        "status": "ok",
        "ai_model_ready": ready,
        "message": "AI model loaded/configured." if ready else "Backend is running; train and install a model to enable real predictions."
    })

@app.post("/api/predict")
def predict_route():
    if "image" not in request.files:
        return jsonify({"error": "Please choose an image file."}), 400
    file = request.files["image"]
    if not file.filename:
        return jsonify({"error": "The selected file has no filename."}), 400
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED:
        return jsonify({"error": "Use JPG, JPEG, PNG, or WEBP images."}), 400

    scan_id = str(uuid.uuid4())
    safe_name = f"{scan_id}.{ext}"
    path = UPLOADS / safe_name
    file.save(path)

    try:
        with Image.open(path) as img:
            img.verify()
    except (UnidentifiedImageError, OSError):
        path.unlink(missing_ok=True)
        return jsonify({"error": "The uploaded file is not a valid image."}), 400

    try:
        result = predict(path)
    except Exception:
        app.logger.exception("Prediction failed")
        result = None

    now = datetime.now(timezone.utc).isoformat()
    if result:
        status, label, confidence = "complete", result["label"], result["confidence"]
    else:
        status, label, confidence = "model_not_ready", None, None

    with db() as conn:
        conn.execute(
            "INSERT INTO scans(id, filename, result, confidence, status, created_at) VALUES(?,?,?,?,?,?)",
            (scan_id, safe_name, label, confidence, status, now)
        )

    if not result:
        return jsonify({
            "scan_id": scan_id,
            "status": "model_not_ready",
            "message": "Image received, but no trained AI model is installed yet. Follow README.md to download data and train the model. No diagnosis was generated."
        }), 503

    return jsonify({
    "scan_id": scan_id,
    "status": "complete",
    "prediction": result["label"],
    "confidence": result["confidence"],
    "recommendations": get_recommendations(result["label"]),
    "note": "Model output is not a confirmed diagnosis. Verify with a local agricultural expert."
})

@app.get("/api/history")
def history():
    with db() as conn:
        rows = conn.execute(
            "SELECT id, result, confidence, status, created_at FROM scans ORDER BY created_at DESC LIMIT 20"
        ).fetchall()
    return jsonify([dict(row) for row in rows])

@app.errorhandler(413)
def too_large(_):
    return jsonify({"error": "Image is too large. Maximum upload size is 8 MB."}), 413

if __name__ == "__main__":
    UPLOADS.mkdir(exist_ok=True)
    MODELS.mkdir(exist_ok=True)
    init_db()
    init_users_db()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=True)

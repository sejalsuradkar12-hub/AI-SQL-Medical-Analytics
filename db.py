"""MySQL persistence helpers. Configure credentials in .env."""
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

def get_engine():
    required = ["DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError(f"Missing environment settings: {', '.join(missing)}. Copy .env.example to .env.")
    url = (
        f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT', '3306')}/{os.getenv('DB_NAME')}"
        "?charset=utf8mb4"
    )
    return create_engine(url, pool_pre_ping=True, future=True)

def save_prediction(image_path, dataset_name, predicted_label, confidence,
                    uncertainty, probabilities, model_name):
    engine = get_engine()
    with engine.begin() as conn:
        result = conn.execute(text("""
            INSERT INTO medical_images (image_path, dataset_name, annotation_status)
            VALUES (:path, :dataset, 'PENDING')
            ON DUPLICATE KEY UPDATE dataset_name = VALUES(dataset_name)
        """), {"path": image_path, "dataset": dataset_name})
        image_id = conn.execute(
            text("SELECT image_id FROM medical_images WHERE image_path=:path"),
            {"path": image_path}
        ).scalar_one()
        conn.execute(text("""
            INSERT INTO predictions
              (image_id, model_name, predicted_label, confidence_score,
               uncertainty_score, class_probabilities)
            VALUES
              (:image_id, :model, :label, :confidence, :uncertainty, :probs)
        """), {
            "image_id": image_id, "model": model_name, "label": predicted_label,
            "confidence": float(confidence), "uncertainty": float(uncertainty),
            "probs": json.dumps(probabilities)
        })
    return image_id

def save_annotation(image_path, true_label, annotator, notes=None):
    engine = get_engine()
    with engine.begin() as conn:
        image_id = conn.execute(
            text("SELECT image_id FROM medical_images WHERE image_path=:path"),
            {"path": image_path}
        ).scalar_one()
        conn.execute(text("""
            INSERT INTO annotations (image_id, true_label, annotator, notes)
            VALUES (:image_id, :label, :annotator, :notes)
        """), {"image_id": image_id, "label": true_label,
               "annotator": annotator, "notes": notes})
        conn.execute(text("""
            UPDATE medical_images SET annotation_status='ANNOTATED'
            WHERE image_id=:image_id
        """), {"image_id": image_id})

def test_connection():
    engine = get_engine()
    with engine.connect() as conn:
        return conn.execute(text("SELECT VERSION()")).scalar_one()

"""Insert clearly synthetic demo records; safe to rerun for fresh sample rows."""
from sqlalchemy import text
from src.db import get_engine

SAMPLES = [
    ("demo/image_001.png", "synthetic-demo", "class_A", 0.91, 0.18, '[0.91, 0.06, 0.03]'),
    ("demo/image_002.png", "synthetic-demo", "class_B", 0.48, 0.96, '[0.48, 0.47, 0.05]'),
    ("demo/image_003.png", "synthetic-demo", "class_A", 0.72, 0.71, '[0.72, 0.20, 0.08]'),
    ("demo/image_004.png", "synthetic-demo", "class_C", 0.88, 0.32, '[0.04, 0.08, 0.88]'),
    ("demo/image_005.png", "synthetic-demo", "class_B", 0.52, 0.99, '[0.25, 0.52, 0.23]'),
]

def main():
    engine = get_engine()
    with engine.begin() as conn:
        for path, dataset, label, confidence, uncertainty, probs in SAMPLES:
            conn.execute(text("""
                INSERT INTO medical_images (image_path, dataset_name, annotation_status)
                VALUES (:path, :dataset, 'PENDING')
                ON DUPLICATE KEY UPDATE dataset_name=VALUES(dataset_name)
            """), {"path": path, "dataset": dataset})
            image_id = conn.execute(
                text("SELECT image_id FROM medical_images WHERE image_path=:path"),
                {"path": path}
            ).scalar_one()
            exists = conn.execute(text("""
                SELECT COUNT(*) FROM predictions
                WHERE image_id=:image_id AND model_name='demo-model-v1'
            """), {"image_id": image_id}).scalar_one()
            if not exists:
                conn.execute(text("""
                    INSERT INTO predictions
                    (image_id, model_name, predicted_label, confidence_score,
                     uncertainty_score, class_probabilities)
                    VALUES (:image_id, 'demo-model-v1', :label, :confidence,
                            :uncertainty, CAST(:probs AS JSON))
                """), {"image_id": image_id, "label": label, "confidence": confidence,
                       "uncertainty": uncertainty, "probs": probs})
    print("Synthetic demo records inserted.")

if __name__ == "__main__":
    main()

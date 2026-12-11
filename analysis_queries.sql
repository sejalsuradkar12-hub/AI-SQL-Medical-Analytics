USE medical_active_learning;

-- 1. Prioritize pending images by uncertainty (active-learning queue).
SELECT mi.image_id, mi.image_path, p.predicted_label,
       p.confidence_score, p.uncertainty_score
FROM medical_images AS mi
JOIN predictions AS p ON p.image_id = mi.image_id
WHERE mi.annotation_status = 'PENDING'
ORDER BY p.uncertainty_score DESC
LIMIT 20;

-- 2. Dataset-level annotation progress (JOIN + conditional aggregation).
SELECT dataset_name,
       COUNT(*) AS total_images,
       SUM(annotation_status = 'ANNOTATED') AS annotated_images,
       SUM(annotation_status = 'PENDING') AS pending_images,
       ROUND(100 * SUM(annotation_status = 'ANNOTATED') / COUNT(*), 2)
         AS annotation_completion_pct
FROM medical_images
GROUP BY dataset_name;

-- 3. Prediction distribution and average confidence.
SELECT predicted_label, COUNT(*) AS predictions,
       ROUND(AVG(confidence_score), 4) AS avg_confidence
FROM predictions
GROUP BY predicted_label
ORDER BY predictions DESC;

-- 4. CTE: compare predicted labels with reviewed ground-truth labels.
WITH reviewed AS (
    SELECT p.image_id, p.predicted_label, a.true_label
    FROM predictions p
    JOIN annotations a ON a.image_id = p.image_id
)
SELECT COUNT(*) AS reviewed_count,
       SUM(predicted_label = true_label) AS correct_count,
       ROUND(100 * AVG(predicted_label = true_label), 2) AS agreement_pct
FROM reviewed;

-- 5. Window function: rank uncertain samples within each dataset.
SELECT dataset_name, image_path, uncertainty_score,
       ROW_NUMBER() OVER (
         PARTITION BY dataset_name ORDER BY uncertainty_score DESC
       ) AS uncertainty_rank
FROM medical_images mi
JOIN predictions p ON p.image_id = mi.image_id;

-- 6. Daily annotation throughput.
SELECT DATE(annotated_at) AS annotation_date,
       COUNT(*) AS annotations_completed
FROM annotations
GROUP BY DATE(annotated_at)
ORDER BY annotation_date;

-- 7. Model run comparison.
SELECT model_name, dataset_name, accuracy, precision_score,
       recall_score, f1_score, run_at
FROM model_runs
ORDER BY f1_score DESC, run_at DESC;

CREATE DATABASE IF NOT EXISTS medical_active_learning
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE medical_active_learning;

CREATE TABLE IF NOT EXISTS medical_images (
    image_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    image_path VARCHAR(500) NOT NULL UNIQUE,
    dataset_name VARCHAR(150) NOT NULL,
    annotation_status ENUM('PENDING','ANNOTATED','EXCLUDED') NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_dataset_status (dataset_name, annotation_status)
);

CREATE TABLE IF NOT EXISTS predictions (
    prediction_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    image_id BIGINT NOT NULL,
    model_name VARCHAR(150) NOT NULL,
    predicted_label VARCHAR(150) NOT NULL,
    confidence_score DECIMAL(7,6) NOT NULL,
    uncertainty_score DECIMAL(7,6) NOT NULL,
    class_probabilities JSON NULL,
    predicted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_prediction_image FOREIGN KEY (image_id)
      REFERENCES medical_images(image_id) ON DELETE CASCADE,
    INDEX idx_uncertainty (uncertainty_score),
    INDEX idx_model_label (model_name, predicted_label)
);

CREATE TABLE IF NOT EXISTS annotations (
    annotation_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    image_id BIGINT NOT NULL,
    true_label VARCHAR(150) NOT NULL,
    annotator VARCHAR(100) NOT NULL,
    notes TEXT NULL,
    annotated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_annotation_image FOREIGN KEY (image_id)
      REFERENCES medical_images(image_id) ON DELETE CASCADE,
    INDEX idx_annotated_at (annotated_at),
    INDEX idx_true_label (true_label)
);

CREATE TABLE IF NOT EXISTS model_runs (
    model_run_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    model_name VARCHAR(150) NOT NULL,
    dataset_name VARCHAR(150) NOT NULL,
    accuracy DECIMAL(7,6) NULL,
    precision_score DECIMAL(7,6) NULL,
    recall_score DECIMAL(7,6) NULL,
    f1_score DECIMAL(7,6) NULL,
    notes TEXT NULL,
    run_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_model_run (model_name, run_at)
);

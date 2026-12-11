# AI + SQL Medical Imaging Analytics (Starter Project)

A starter integration showing how an active-learning medical-imaging workflow can store prediction and annotation metadata in MySQL and report on it through Streamlit.

> **Important:** This is a project scaffold, not a clinically validated diagnostic system. The sample records are synthetic. Do not upload patient-identifiable or confidential medical data. Connect your own approved dataset and trained model before describing model results.

## Architecture

1. Your image pipeline loads an image and produces class probabilities.
2. `src/active_learning.py` calculates an uncertainty score and selects high-uncertainty samples.
3. `src/db.py` stores image metadata, predictions, and annotation status in MySQL.
4. `app/dashboard.py` reads SQL aggregates and displays annotation progress.

## Features

- MySQL schema with images, predictions, annotations, and model runs
- SQLAlchemy connection layer using environment variables
- Prediction persistence and uncertainty-based sample selection
- Streamlit dashboard with SQL-backed KPIs and tables
- SQL examples using joins, grouping, CTEs, and window functions
- Synthetic demo data loader

## Requirements

- Python 3.10+
- MySQL 8.0+
- Optional: your existing PyTorch/ResNet model and image dataset

## Setup

### 1. Create a database

Run the schema file in MySQL Workbench or the MySQL command line:

```bash
mysql -u root -p < sql/schema.sql
```

The schema creates a database named `medical_active_learning`. If you already have a database with that name, back it up first.

### 2. Configure environment

Copy `.env.example` to `.env` and update the MySQL credentials.

```bash
cp .env.example .env
```

Example:
```env
DB_HOST=localhost
DB_PORT=3306
DB_NAME=medical_active_learning
DB_USER=root
DB_PASSWORD=your_password
```

### 3. Install packages

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 4. Insert synthetic demo records

```bash
python -m src.seed_demo
```

### 5. Run dashboard

```bash
streamlit run app/dashboard.py
```

## Connect your existing AI model

In your model inference pipeline, after obtaining probabilities for an image, call:

```python
from src.db import save_prediction
from src.active_learning import uncertainty_score

probabilities = [0.10, 0.75, 0.15]  # Replace with model output
score = uncertainty_score(probabilities)

save_prediction(
    image_path="data/images/example.png",
    dataset_name="your_dataset",
    predicted_label="class_1",  # Replace with predicted class
    confidence=max(probabilities),
    uncertainty=score,
    probabilities=probabilities,
    model_name="your_resnet_model",
)
```

The example above stores metadata and a path, not the image bytes. Keep image files in an approved local or secured storage location. Do not store patient names, IDs, or other identifying details in this demo schema.

## Mark an image as annotated

```python
from src.db import save_annotation

save_annotation(
    image_path="data/images/example.png",
    true_label="class_1",
    annotator="reviewer_1",
    notes="Reviewed for research dataset",
)
```

Use pseudonymous reviewer labels only.

## SQL examples

See `sql/analysis_queries.sql` for:
- pending annotations ranked by uncertainty
- prediction/annotation joins
- class distribution
- daily annotation throughput
- model confidence ranking with window functions
- annotation completion rate

## Project structure

```text
AI_SQL_Medical_Analytics/
├── app/dashboard.py
├── src/active_learning.py
├── src/db.py
├── src/seed_demo.py
├── sql/schema.sql
├── sql/analysis_queries.sql
├── .env.example
├── requirements.txt
└── README.md
```

## Limitations and next steps

- The demo seed data is synthetic.
- The starter does not train a model. Connect your already-trained model or add your training code.
- `image_path` is metadata only; images are not uploaded to MySQL.
- Validate the schema and pipeline with non-sensitive test data before using it in research.
- Add authentication, access controls, audit logging, backups, and institutional approvals before handling real medical data.

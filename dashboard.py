import streamlit as st
import pandas as pd
from sqlalchemy import text
from src.db import get_engine, test_connection

st.set_page_config(page_title="Medical Active Learning Analytics", layout="wide")
st.title("AI + SQL Medical Active Learning Analytics")
st.caption("Research/demo dashboard • synthetic data unless you connect your own approved dataset")

try:
    engine = get_engine()
    with engine.connect() as conn:
        version = conn.execute(text("SELECT VERSION()")).scalar_one()
        total = conn.execute(text("SELECT COUNT(*) FROM medical_images")).scalar_one()
        annotated = conn.execute(text(
            "SELECT COUNT(*) FROM medical_images WHERE annotation_status='ANNOTATED'"
        )).scalar_one()
        pending = total - annotated

        c1, c2, c3 = st.columns(3)
        c1.metric("Images in database", total)
        c2.metric("Annotated", annotated)
        c3.metric("Pending", pending)
        st.caption(f"Connected to MySQL {version}")

        st.subheader("Highest-uncertainty samples to review")
        queue = pd.read_sql(text("""
            SELECT mi.image_id, mi.dataset_name, mi.image_path,
                   p.predicted_label, p.confidence_score, p.uncertainty_score
            FROM medical_images mi
            JOIN predictions p ON p.image_id = mi.image_id
            WHERE mi.annotation_status='PENDING'
            ORDER BY p.uncertainty_score DESC
            LIMIT 20
        """), conn)
        st.dataframe(queue, use_container_width=True)

        st.subheader("Prediction distribution")
        distribution = pd.read_sql(text("""
            SELECT predicted_label, COUNT(*) AS sample_count,
                   ROUND(AVG(confidence_score), 3) AS avg_confidence
            FROM predictions GROUP BY predicted_label
            ORDER BY sample_count DESC
        """), conn)
        if not distribution.empty:
            st.bar_chart(distribution.set_index("predicted_label")["sample_count"])
            st.dataframe(distribution, use_container_width=True)

        st.subheader("Recent annotation records")
        annotations = pd.read_sql(text("""
            SELECT a.annotation_id, mi.image_path, a.true_label,
                   a.annotator, a.annotated_at
            FROM annotations a
            JOIN medical_images mi ON mi.image_id=a.image_id
            ORDER BY a.annotated_at DESC LIMIT 20
        """), conn)
        st.dataframe(annotations, use_container_width=True)

except Exception as exc:
    st.error("Could not connect to MySQL or read the schema.")
    st.code(str(exc))
    st.info("Check that MySQL is running, .env is configured, and sql/schema.sql has been executed.")

"""PDF Reports interface for LifeOps AI."""

import os
from pathlib import Path
from datetime import datetime
import streamlit as st

from tools.report_tools import generate_weekly_report

REPORT_DIR = "reports"


def render_reports():
    st.markdown("## 📑 PDF Administration Reports")
    st.markdown("Compile comprehensive, downloadable PDF status reports generated via ReportLab.")

    Path(REPORT_DIR).mkdir(parents=True, exist_ok=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("Generate a real-time audit report covering completed tasks, active deadlines, and overdue items.")
    with col2:
        if st.button("📄 Generate New Weekly Report", type="primary", use_container_width=True):
            with st.spinner("Compiling database records into PDF..."):
                res = generate_weekly_report()
                if res["success"]:
                    st.success(f"✅ Generated `{res['filename']}`!")
                    st.rerun()
                else:
                    st.error(f"❌ Failed to generate report: {res.get('error')}")

    st.markdown("---")

    # List Existing Generated Reports
    st.markdown("### 🗄️ Available Downloadable Reports")

    report_files = sorted(
        Path(REPORT_DIR).glob("*.pdf"),
        key=os.path.getmtime,
        reverse=True
    )

    if not report_files:
        st.info("No PDF reports generated yet. Click 'Generate New Weekly Report' above to create your first report.")
        return

    for pdf_path in report_files:
        stat = pdf_path.stat()
        file_size_kb = round(stat.st_size / 1024, 1)
        mod_time = datetime.fromtimestamp(stat.st_mtime).strftime("%B %d, %Y at %I:%M %p")

        with st.container():
            c_name, c_meta, c_dl = st.columns([3, 2, 2])

            with c_name:
                st.markdown(f"📄 **{pdf_path.name}**")
                st.caption(f"Size: {file_size_kb} KB | Path: `{pdf_path.name}`")

            with c_meta:
                st.caption(f"Compiled on:\n{mod_time}")

            with c_dl:
                with open(pdf_path, "rb") as f:
                    pdf_bytes = f.read()

                st.download_button(
                    label="⬇️ Download PDF",
                    data=pdf_bytes,
                    file_name=pdf_path.name,
                    mime="application/pdf",
                    key=f"dl_{pdf_path.name}",
                    use_container_width=True
                )

            st.markdown("<hr style='margin: 8px 0; border: none; border-top: 1px solid #f0f0f0;'>", unsafe_allow_html=True)

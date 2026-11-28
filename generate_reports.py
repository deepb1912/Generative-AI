"""
LifeOps AI Academic Project Report Generator
Compiles:
1. LifeOps_AI_Project_Report.docx (Word Document)
2. LifeOps_AI_Project_Report.pdf (Adobe PDF via ReportLab)
Matches the exact 18-section academic report structure of the reference report.
"""

import os
import sys
from pathlib import Path
from datetime import datetime

# Import report content
from report_content import (
    PROJECT_METADATA,
    SECTION_1,
    SECTION_2,
    SECTION_3,
    SECTION_4,
    SECTION_5,
    SECTION_6,
    SECTION_7,
    SECTION_8,
    SECTION_9,
    SECTION_10,
    SECTION_11,
    SECTION_12,
    SECTION_13,
    SECTION_14,
    SECTION_15,
    SECTION_16,
    SECTION_17,
    SECTION_18
)

# ReportLab imports
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

# python-docx imports
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

OUTPUT_DIR = Path("C:/Users/deepb/Downloads/Generative AI")
DOCX_PATH = OUTPUT_DIR / "LifeOps_AI_Project_Report.docx"
PDF_PATH = OUTPUT_DIR / "LifeOps_AI_Project_Report.pdf"


# ==============================================================================
# REPORTLAB NUMBERED CANVAS (Running Header & Footer with Page X of Y)
# ==============================================================================
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, total_pages):
        # Omit headers and footers on cover page
        if self._pageNumber > 1:
            self.saveState()
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(colors.HexColor("#1E3A8A"))
            self.drawString(54, 755, "LifeOps AI: Agentic RAG-Based Personal Administration Assistant")
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor("#6B7280"))
            self.drawRightString(558, 755, "B.Tech Final Year Project Report")
            self.setStrokeColor(colors.HexColor("#D1D5DB"))
            self.setLineWidth(0.5)
            self.line(54, 747, 558, 747)

            # Footer
            self.setFont("Helvetica", 8)
            self.drawString(54, 36, "Ajeenkya D Y Patil University, School of Engineering")
            page_text = f"Page {self._pageNumber} of {total_pages}"
            self.drawRightString(558, 36, page_text)
            self.line(54, 46, 558, 46)
            self.restoreState()


# ==============================================================================
# DOCX FORMATTING HELPERS
# ==============================================================================
def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def style_docx_table_header(row, col_widths, bg_color="1E3A8A"):
    for idx, cell in enumerate(row.cells):
        cell.width = col_widths[idx]
        set_cell_background(cell, bg_color)
        set_cell_margins(cell, top=120, bottom=120, left=150, right=150)
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.font.size = Pt(9)
                run.font.name = "Calibri"

def style_docx_table_row(row, col_widths, is_even=False):
    bg_color = "F9FAFB" if is_even else "FFFFFF"
    for idx, cell in enumerate(row.cells):
        cell.width = col_widths[idx]
        set_cell_background(cell, bg_color)
        set_cell_margins(cell, top=80, bottom=80, left=150, right=150)
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.size = Pt(8.5)
                run.font.color.rgb = RGBColor(31, 41, 55)
                run.font.name = "Calibri"


# ==============================================================================
# BUILD WORD (.DOCX) DOCUMENT
# ==============================================================================
def generate_docx_report():
    print(f"Generating Word Document: {DOCX_PATH}...")
    doc = docx.Document()

    # Set 0.75-inch margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    # PAGE 1: TITLE PAGE
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_uni = p_inst.add_run(PROJECT_METADATA["university"].upper() + "\n")
    r_uni.font.name = "Calibri"
    r_uni.font.size = Pt(13)
    r_uni.font.bold = True
    r_uni.font.color.rgb = RGBColor(30, 58, 138)

    r_prog = p_inst.add_run(f"{PROJECT_METADATA['programme']} |\nFINAL YEAR - PROJECT REPORT\n\n")
    r_prog.font.name = "Calibri"
    r_prog.font.size = Pt(11)
    r_prog.font.bold = True
    r_prog.font.color.rgb = RGBColor(75, 85, 99)

    p_hr1 = doc.add_paragraph()
    p_hr1.paragraph_format.space_after = Pt(20)
    r_line1 = p_hr1.add_run("_______________________________________________________________________________")
    r_line1.font.color.rgb = RGBColor(30, 58, 138)
    r_line1.font.bold = True

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(24)
    p_title.paragraph_format.space_after = Pt(24)
    r_title = p_title.add_run(PROJECT_METADATA["title"])
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(22)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(30, 58, 138)

    p_hr2 = doc.add_paragraph()
    p_hr2.paragraph_format.space_after = Pt(40)
    r_line2 = p_hr2.add_run("_______________________________________________________________________________")
    r_line2.font.color.rgb = RGBColor(30, 58, 138)
    r_line2.font.bold = True

    # Author Metadata Table
    meta_table = doc.add_table(rows=6, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_data = [
        ("Submitted by:", PROJECT_METADATA["student_name"]),
        ("URN :", PROJECT_METADATA["urn"]),
        ("Programme :", PROJECT_METADATA["programme"]),
        ("Project Type :", PROJECT_METADATA["project_type"]),
        ("University :", PROJECT_METADATA["university"]),
        ("Date :", PROJECT_METADATA["date"])
    ]
    meta_widths = [Inches(2.2), Inches(4.5)]
    for idx, (label, val) in enumerate(meta_data):
        row = meta_table.rows[idx]
        cell_lbl, cell_val = row.cells[0], row.cells[1]
        cell_lbl.width, cell_val.width = meta_widths[0], meta_widths[1]
        set_cell_background(cell_lbl, "F3F4F6")
        set_cell_background(cell_val, "FFFFFF")
        set_cell_margins(cell_lbl, 100, 100, 150, 150)
        set_cell_margins(cell_val, 100, 100, 150, 150)
        p_l = cell_lbl.paragraphs[0]
        r_l = p_l.add_run(label)
        r_l.font.bold = True
        r_l.font.size = Pt(9.5)
        p_v = cell_val.paragraphs[0]
        r_v = p_v.add_run(val)
        r_v.font.size = Pt(9.5)

    doc.add_page_break()

    # PAGE 2: TABLE OF CONTENTS
    h_toc = doc.add_heading("Table of Contents", level=1)
    h_toc.paragraph_format.space_after = Pt(14)
    for run in h_toc.runs:
        run.font.color.rgb = RGBColor(30, 58, 138)

    toc_items = [
        ("1. Abstract and Objectives", "3"),
        ("2. Introduction and Problem Statement", "4"),
        ("3. Literature Review and Related Work", "5"),
        ("4. Requirements and System Analysis", "7"),
        ("5. System Architecture and Technology Stack", "8"),
        ("6. LangGraph Workflow Design", "10"),
        ("7. Retrieval-Augmented Generation Pipeline", "12"),
        ("8. Structured Extraction and Prompt Design", "14"),
        ("9. Tool Calling and Database Integrations", "15"),
        ("10. Human-in-the-Loop Review, State Management and Session Handling", "18"),
        ("11. Frontend Design and User Experience", "19"),
        ("12. Implementation, Configuration and Deployment", "21"),
        ("13. Testing, Results and Evaluation", "22"),
        ("14. Challenges Faced and Solutions", "24"),
        ("15. Limitations and Future Work", "25"),
        ("16. Conclusion", "26"),
        ("17. References", "26"),
        ("18. Appendices", "27")
    ]
    for section_name, pg in toc_items:
        p_toc = doc.add_paragraph()
        p_toc.paragraph_format.space_after = Pt(4)
        r_sec = p_toc.add_run(section_name)
        r_sec.font.name = "Calibri"
        r_sec.font.size = Pt(10)
        r_sec.font.color.rgb = RGBColor(31, 41, 55)

        # Tab leader
        r_dots = p_toc.add_run(" " + "." * (75 - len(section_name)) + " ")
        r_dots.font.color.rgb = RGBColor(156, 163, 175)
        r_pg = p_toc.add_run(pg)
        r_pg.font.bold = True
        r_pg.font.color.rgb = RGBColor(30, 58, 138)

    doc.add_page_break()

    # SECTION 1
    h1 = doc.add_heading("1. Abstract and Objectives", level=1)
    for run in h1.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h1_1 = doc.add_heading("1.1 Abstract", level=2)
    for run in h1_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for para in SECTION_1["abstract"].split("\n\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(6)

    h1_2 = doc.add_heading("1.2 Objectives", level=2)
    for run in h1_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for idx, obj in enumerate(SECTION_1["objectives"], start=1):
        p = doc.add_paragraph(f"{idx}. {obj}")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15

    h1_3 = doc.add_heading("1.3 Learning Outcomes Addressed", level=2)
    for run in h1_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    lo_table = doc.add_table(rows=len(SECTION_1["learning_outcomes_table"]), cols=2)
    lo_widths = [Inches(4.8), Inches(2.2)]
    for r_idx, row in enumerate(SECTION_1["learning_outcomes_table"]):
        doc_row = lo_table.rows[r_idx]
        for c_idx, val in enumerate(row):
            doc_row.cells[c_idx].paragraphs[0].text = val
        if r_idx == 0:
            style_docx_table_header(doc_row, lo_widths)
        else:
            style_docx_table_row(doc_row, lo_widths, is_even=(r_idx % 2 == 0))
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 2
    h2 = doc.add_heading("2. Introduction and Problem Statement", level=1)
    for run in h2.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h2_1 = doc.add_heading("2.1 Background", level=2)
    for run in h2_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for para in SECTION_2["background"].split("\n\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(6)

    h2_2 = doc.add_heading("2.2 Problem Statement", level=2)
    for run in h2_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for para in SECTION_2["problem_statement"].split("\n\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(6)

    h2_3 = doc.add_heading("2.3 Scope and Assumptions", level=2)
    for run in h2_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for item in SECTION_2["scope_and_assumptions"]:
        p = doc.add_paragraph(f"- {item}")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15

    h2_4 = doc.add_heading("2.4 Contributions", level=2)
    for run in h2_4.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for idx, item in enumerate(SECTION_2["contributions"], start=1):
        p = doc.add_paragraph(f"{idx}. {item}")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 3
    h3 = doc.add_heading("3. Literature Review and Related Work", level=1)
    for run in h3.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h3_1 = doc.add_heading("3.1 Retrieval-Augmented Generation", level=2)
    for run in h3_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_3["rag_review"]).paragraph_format.line_spacing = 1.15

    h3_2 = doc.add_heading("3.2 Academic Administration and Document Automation", level=2)
    for run in h3_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_3["summarization_review"]).paragraph_format.line_spacing = 1.15

    h3_3 = doc.add_heading("3.3 Tool Use and Language Agents", level=2)
    for run in h3_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_3["tool_use_review"]).paragraph_format.line_spacing = 1.15

    h3_4 = doc.add_heading("3.4 Human Oversight and Task Grounding", level=2)
    for run in h3_4.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_3["human_oversight_review"]).paragraph_format.line_spacing = 1.15

    h3_5 = doc.add_heading("3.5 Research Gap", level=2)
    for run in h3_5.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    gap_table = doc.add_table(rows=len(SECTION_3["research_gap_table"]), cols=5)
    gap_widths = [Inches(1.8), Inches(1.2), Inches(1.3), Inches(1.3), Inches(1.4)]
    for r_idx, row in enumerate(SECTION_3["research_gap_table"]):
        doc_row = gap_table.rows[r_idx]
        for c_idx, val in enumerate(row):
            doc_row.cells[c_idx].paragraphs[0].text = val
        if r_idx == 0:
            style_docx_table_header(doc_row, gap_widths)
        else:
            style_docx_table_row(doc_row, gap_widths, is_even=(r_idx % 2 == 0))
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 4
    h4 = doc.add_heading("4. Requirements and System Analysis", level=1)
    for run in h4.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h4_1 = doc.add_heading("4.1 Stakeholders and Use Cases", level=2)
    for run in h4_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    sh_table = doc.add_table(rows=len(SECTION_4["stakeholders"]) + 1, cols=2)
    sh_widths = [Inches(2.2), Inches(4.8)]
    style_docx_table_header(sh_table.rows[0], sh_widths)
    sh_table.rows[0].cells[0].paragraphs[0].text = "Stakeholder"
    sh_table.rows[0].cells[1].paragraphs[0].text = "Operational Needs and Academic Role"
    for idx, (sh, need) in enumerate(SECTION_4["stakeholders"], start=1):
        r = sh_table.rows[idx]
        r.cells[0].paragraphs[0].text = sh
        r.cells[1].paragraphs[0].text = need
        style_docx_table_row(r, sh_widths, is_even=(idx % 2 == 0))

    h4_2 = doc.add_heading("4.2 Functional Requirements", level=2)
    for run in h4_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    fr_table = doc.add_table(rows=len(SECTION_4["functional_requirements"]), cols=3)
    fr_widths = [Inches(0.8), Inches(4.2), Inches(2.0)]
    for r_idx, row in enumerate(SECTION_4["functional_requirements"]):
        doc_row = fr_table.rows[r_idx]
        for c_idx, val in enumerate(row):
            doc_row.cells[c_idx].paragraphs[0].text = val
        if r_idx == 0:
            style_docx_table_header(doc_row, fr_widths)
        else:
            style_docx_table_row(doc_row, fr_widths, is_even=(r_idx % 2 == 0))

    h4_3 = doc.add_heading("4.3 Non-Functional Requirements", level=2)
    for run in h4_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    nfr_table = doc.add_table(rows=len(SECTION_4["non_functional_requirements"]) + 1, cols=2)
    nfr_widths = [Inches(2.0), Inches(5.0)]
    style_docx_table_header(nfr_table.rows[0], nfr_widths)
    nfr_table.rows[0].cells[0].paragraphs[0].text = "Quality Attribute"
    nfr_table.rows[0].cells[1].paragraphs[0].text = "Technical Specification"
    for idx, (dim, spec) in enumerate(SECTION_4["non_functional_requirements"], start=1):
        r = nfr_table.rows[idx]
        r.cells[0].paragraphs[0].text = dim
        r.cells[1].paragraphs[0].text = spec
        style_docx_table_row(r, nfr_widths, is_even=(idx % 2 == 0))

    h4_4 = doc.add_heading("4.4 Constraints", level=2)
    for run in h4_4.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for c in SECTION_4["constraints"]:
        p = doc.add_paragraph(f"- {c}")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 5
    h5 = doc.add_heading("5. System Architecture and Technology Stack", level=1)
    for run in h5.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h5_1 = doc.add_heading("5.1 Architectural Overview", level=2)
    for run in h5_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_5["architectural_overview"]).paragraph_format.line_spacing = 1.15
    
    tiers_table = doc.add_table(rows=len(SECTION_5["tiers_table"]), cols=3)
    t_widths = [Inches(1.8), Inches(2.2), Inches(3.0)]
    for r_idx, row in enumerate(SECTION_5["tiers_table"]):
        doc_row = tiers_table.rows[r_idx]
        for c_idx, val in enumerate(row):
            doc_row.cells[c_idx].paragraphs[0].text = val
        if r_idx == 0:
            style_docx_table_header(doc_row, t_widths)
        else:
            style_docx_table_row(doc_row, t_widths, is_even=(r_idx % 2 == 0))

    h5_2 = doc.add_heading("5.2 Technology Stack", level=2)
    for run in h5_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    ts_table = doc.add_table(rows=len(SECTION_5["tech_stack_table"]), cols=4)
    ts_widths = [Inches(1.5), Inches(1.1), Inches(1.6), Inches(2.8)]
    for r_idx, row in enumerate(SECTION_5["tech_stack_table"]):
        doc_row = ts_table.rows[r_idx]
        for c_idx, val in enumerate(row):
            doc_row.cells[c_idx].paragraphs[0].text = val
        if r_idx == 0:
            style_docx_table_header(doc_row, ts_widths)
        else:
            style_docx_table_row(doc_row, ts_widths, is_even=(r_idx % 2 == 0))

    h5_3 = doc.add_heading("5.3 Project Structure", level=2)
    for run in h5_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    p_code = doc.add_paragraph(SECTION_5["project_structure_text"])
    p_code.paragraph_format.line_spacing = 1.0
    for run in p_code.runs:
        run.font.name = "Courier New"
        run.font.size = Pt(8)
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 6
    h6 = doc.add_heading("6. LangGraph Workflow Design", level=1)
    for run in h6.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h6_1 = doc.add_heading("6.1 Why a Graph", level=2)
    for run in h6_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for para in SECTION_6["why_graph"].split("\n\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(6)

    h6_2 = doc.add_heading("6.2 Shared State", level=2)
    for run in h6_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    st_table = doc.add_table(rows=len(SECTION_6["shared_state_table"]), cols=3)
    st_widths = [Inches(1.5), Inches(2.3), Inches(3.2)]
    for r_idx, row in enumerate(SECTION_6["shared_state_table"]):
        doc_row = st_table.rows[r_idx]
        for c_idx, val in enumerate(row):
            doc_row.cells[c_idx].paragraphs[0].text = val
        if r_idx == 0:
            style_docx_table_header(doc_row, st_widths)
        else:
            style_docx_table_row(doc_row, st_widths, is_even=(r_idx % 2 == 0))

    h6_3 = doc.add_heading("6.3 Nodes", level=2)
    for run in h6_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    n_table = doc.add_table(rows=len(SECTION_6["nodes_table"]), cols=4)
    n_widths = [Inches(1.2), Inches(2.6), Inches(1.6), Inches(1.6)]
    for r_idx, row in enumerate(SECTION_6["nodes_table"]):
        doc_row = n_table.rows[r_idx]
        for c_idx, val in enumerate(row):
            doc_row.cells[c_idx].paragraphs[0].text = val
        if r_idx == 0:
            style_docx_table_header(doc_row, n_widths)
        else:
            style_docx_table_row(doc_row, n_widths, is_even=(r_idx % 2 == 0))

    h6_4 = doc.add_heading("6.4 Routing Logic", level=2)
    for run in h6_4.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for para in SECTION_6["routing_logic"].split("\n\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(6)
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 7
    h7 = doc.add_heading("7. Retrieval-Augmented Generation Pipeline", level=1)
    for run in h7.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h7_1 = doc.add_heading("7.1 Knowledge Base", level=2)
    for run in h7_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_7["knowledge_base"]).paragraph_format.line_spacing = 1.15

    h7_2 = doc.add_heading("7.2 Ingestion & Document Processing", level=2)
    for run in h7_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for para in SECTION_7["ingestion"].split("\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(4)

    h7_3 = doc.add_heading("7.3 Semantic Embeddings & ChromaDB", level=2)
    for run in h7_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_7["embeddings_and_chroma"]).paragraph_format.line_spacing = 1.15

    h7_4 = doc.add_heading("7.4 Retrieval Strategies & Relevance Thresholding", level=2)
    for run in h7_4.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_7["retrieval_strategies"]).paragraph_format.line_spacing = 1.15

    h7_5 = doc.add_heading("7.5 Worked Example", level=2)
    for run in h7_5.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for line in SECTION_7["worked_example"].split("\n"):
        p = doc.add_paragraph(line)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(3)

    h7_6 = doc.add_heading("7.6 Limitations of the Retrieval Component", level=2)
    for run in h7_6.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_7["retrieval_limitations"]).paragraph_format.line_spacing = 1.15
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 8
    h8 = doc.add_heading("8. Structured Extraction and Prompt Design", level=1)
    for run in h8.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h8_1 = doc.add_heading("8.1 Typed Schemas", level=2)
    for run in h8_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    sc_table = doc.add_table(rows=len(SECTION_8["schemas"]) + 1, cols=3)
    sc_widths = [Inches(1.4), Inches(3.2), Inches(2.4)]
    style_docx_table_header(sc_table.rows[0], sc_widths)
    sc_table.rows[0].cells[0].paragraphs[0].text = "Entity"
    sc_table.rows[0].cells[1].paragraphs[0].text = "Fields & Types"
    sc_table.rows[0].cells[2].paragraphs[0].text = "Storage Target & Constraints"
    for idx, (ent, flds, tgt) in enumerate(SECTION_8["schemas"], start=1):
        r = sc_table.rows[idx]
        r.cells[0].paragraphs[0].text = ent
        r.cells[1].paragraphs[0].text = flds
        r.cells[2].paragraphs[0].text = tgt
        style_docx_table_row(r, sc_widths, is_even=(idx % 2 == 0))

    h8_2 = doc.add_heading("8.2 System Prompts and Grounding", level=2)
    for run in h8_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for para in SECTION_8["prompts_text"].split("\n\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(4)

    h8_3 = doc.add_heading("8.3 Defensive Normalization & Date Parsing", level=2)
    for run in h8_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for para in SECTION_8["normalization"].split("\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(3)
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 9
    h9 = doc.add_heading("9. Tool Calling and Database Integrations", level=1)
    for run in h9.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h9_1 = doc.add_heading("9.1 The 8 Tools Detailed Specification", level=2)
    for run in h9_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    tl_table = doc.add_table(rows=len(SECTION_9["tools_table"]), cols=4)
    tl_widths = [Inches(1.8), Inches(1.8), Inches(1.5), Inches(1.9)]
    for r_idx, row in enumerate(SECTION_9["tools_table"]):
        doc_row = tl_table.rows[r_idx]
        for c_idx, val in enumerate(row):
            doc_row.cells[c_idx].paragraphs[0].text = val
        if r_idx == 0:
            style_docx_table_header(doc_row, tl_widths)
        else:
            style_docx_table_row(doc_row, tl_widths, is_even=(r_idx % 2 == 0))

    h9_2 = doc.add_heading("9.2 SQLite Database Layer & Schema", level=2)
    for run in h9_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_9["database_architecture"]).paragraph_format.line_spacing = 1.15

    h9_3 = doc.add_heading("9.3 Date Math Engine", level=2)
    for run in h9_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_9["date_math_engine"]).paragraph_format.line_spacing = 1.15

    h9_4 = doc.add_heading("9.4 ReportLab PDF Engine", level=2)
    for run in h9_4.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_9["reportlab_engine"]).paragraph_format.line_spacing = 1.15

    h9_5 = doc.add_heading("9.5 Security Considerations", level=2)
    for run in h9_5.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for item in SECTION_9["security_considerations"]:
        p = doc.add_paragraph(f"- {item}")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 10
    h10 = doc.add_heading("10. Human-in-the-Loop Review, State Management and Session Handling", level=1)
    for run in h10.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h10_1 = doc.add_heading("10.1 The Review Flow", level=2)
    for run in h10_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_10["review_flow"]).paragraph_format.line_spacing = 1.15

    h10_2 = doc.add_heading("10.2 State Persistence across Sessions", level=2)
    for run in h10_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_10["state_persistence"]).paragraph_format.line_spacing = 1.15

    h10_3 = doc.add_heading("10.3 Tool Execution Transparency", level=2)
    for run in h10_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_10["transparency"]).paragraph_format.line_spacing = 1.15

    h10_4 = doc.add_heading("10.4 Error Handling & Defensive Recovery", level=2)
    for run in h10_4.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    eh_table = doc.add_table(rows=len(SECTION_10["error_handling"]) + 1, cols=2)
    eh_widths = [Inches(2.2), Inches(4.8)]
    style_docx_table_header(eh_table.rows[0], eh_widths)
    eh_table.rows[0].cells[0].paragraphs[0].text = "Operational Scenario"
    eh_table.rows[0].cells[1].paragraphs[0].text = "Defensive Handling Mechanism"
    for idx, (sc, hm) in enumerate(SECTION_10["error_handling"], start=1):
        r = eh_table.rows[idx]
        r.cells[0].paragraphs[0].text = sc
        r.cells[1].paragraphs[0].text = hm
        style_docx_table_row(r, eh_widths, is_even=(idx % 2 == 0))
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 11
    h11 = doc.add_heading("11. Frontend Design and User Experience", level=1)
    for run in h11.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h11_1 = doc.add_heading("11.1 Design Goals", level=2)
    for run in h11_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for para in SECTION_11["design_goals"].split("\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(4)

    h11_2 = doc.add_heading("11.2 Dashboard Navigation & Views", level=2)
    for run in h11_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    scs_table = doc.add_table(rows=len(SECTION_11["screens_table"]), cols=3)
    scs_widths = [Inches(1.6), Inches(2.8), Inches(2.6)]
    for r_idx, row in enumerate(SECTION_11["screens_table"]):
        doc_row = scs_table.rows[r_idx]
        for c_idx, val in enumerate(row):
            doc_row.cells[c_idx].paragraphs[0].text = val
        if r_idx == 0:
            style_docx_table_header(doc_row, scs_widths)
        else:
            style_docx_table_row(doc_row, scs_widths, is_even=(r_idx % 2 == 0))

    h11_3 = doc.add_heading("11.3 Design Decisions", level=2)
    for run in h11_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    doc.add_paragraph(SECTION_11["design_decisions"]).paragraph_format.line_spacing = 1.15
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 12
    h12 = doc.add_heading("12. Implementation, Configuration and Deployment", level=1)
    for run in h12.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h12_1 = doc.add_heading("12.1 Installation", level=2)
    for run in h12_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for para in SECTION_12["installation_steps"].split("\n\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(4)

    h12_2 = doc.add_heading("12.2 Configuration (.env)", level=2)
    for run in h12_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    cfg_table = doc.add_table(rows=len(SECTION_12["configuration_table"]), cols=3)
    cfg_widths = [Inches(2.4), Inches(1.8), Inches(2.8)]
    for r_idx, row in enumerate(SECTION_12["configuration_table"]):
        doc_row = cfg_table.rows[r_idx]
        for c_idx, val in enumerate(row):
            doc_row.cells[c_idx].paragraphs[0].text = val
        if r_idx == 0:
            style_docx_table_header(doc_row, cfg_widths)
        else:
            style_docx_table_row(doc_row, cfg_widths, is_even=(r_idx % 2 == 0))
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 13
    h13 = doc.add_heading("13. Testing, Results and Evaluation", level=1)
    for run in h13.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h13_1 = doc.add_heading("13.1 Test Setup & Sample Datasets", level=2)
    for run in h13_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for para in SECTION_13["test_setup"].split("\n\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(4)

    h13_2 = doc.add_heading("13.2 Functional Test Cases", level=2)
    for run in h13_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    tc_table = doc.add_table(rows=len(SECTION_13["functional_test_cases"]), cols=4)
    tc_widths = [Inches(0.6), Inches(2.0), Inches(2.4), Inches(2.0)]
    for r_idx, row in enumerate(SECTION_13["functional_test_cases"]):
        doc_row = tc_table.rows[r_idx]
        for c_idx, val in enumerate(row):
            doc_row.cells[c_idx].paragraphs[0].text = val
        if r_idx == 0:
            style_docx_table_header(doc_row, tc_widths)
        else:
            style_docx_table_row(doc_row, tc_widths, is_even=(r_idx % 2 == 0))

    h13_3 = doc.add_heading("13.3 Performance Observations", level=2)
    for run in h13_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    pf_table = doc.add_table(rows=len(SECTION_13["performance_table"]) + 1, cols=3)
    pf_widths = [Inches(2.5), Inches(2.0), Inches(2.5)]
    style_docx_table_header(pf_table.rows[0], pf_widths)
    pf_table.rows[0].cells[0].paragraphs[0].text = "Component / Workflow Step"
    pf_table.rows[0].cells[1].paragraphs[0].text = "Measured Execution Time"
    pf_table.rows[0].cells[2].paragraphs[0].text = "Performance Observations"
    for idx, (cp, tm, ob) in enumerate(SECTION_13["performance_table"], start=1):
        r = pf_table.rows[idx]
        r.cells[0].paragraphs[0].text = cp
        r.cells[1].paragraphs[0].text = tm
        r.cells[2].paragraphs[0].text = ob
        style_docx_table_row(r, pf_widths, is_even=(idx % 2 == 0))

    h13_4 = doc.add_heading("13.4 Quantitative Evaluation Benchmark Results", level=2)
    for run in h13_4.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    bm_table = doc.add_table(rows=len(SECTION_13["evaluation_benchmark_table"]) + 1, cols=4)
    bm_widths = [Inches(2.2), Inches(1.6), Inches(1.8), Inches(1.4)]
    style_docx_table_header(bm_table.rows[0], bm_widths)
    bm_table.rows[0].cells[0].paragraphs[0].text = "Evaluation Metric"
    bm_table.rows[0].cells[1].paragraphs[0].text = "Target Threshold"
    bm_table.rows[0].cells[2].paragraphs[0].text = "Measured Result"
    bm_table.rows[0].cells[3].paragraphs[0].text = "Validation Status"
    for idx, (em, tt, mr, vs) in enumerate(SECTION_13["evaluation_benchmark_table"], start=1):
        r = bm_table.rows[idx]
        r.cells[0].paragraphs[0].text = em
        r.cells[1].paragraphs[0].text = tt
        r.cells[2].paragraphs[0].text = mr
        r.cells[3].paragraphs[0].text = vs
        style_docx_table_row(r, bm_widths, is_even=(idx % 2 == 0))
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 14
    h14 = doc.add_heading("14. Challenges Faced and Solutions", level=1)
    for run in h14.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    ch_table = doc.add_table(rows=len(SECTION_14["challenges_table"]) + 1, cols=3)
    ch_widths = [Inches(2.0), Inches(2.5), Inches(2.5)]
    style_docx_table_header(ch_table.rows[0], ch_widths)
    ch_table.rows[0].cells[0].paragraphs[0].text = "Engineering Challenge"
    ch_table.rows[0].cells[1].paragraphs[0].text = "Root Cause Analysis"
    ch_table.rows[0].cells[2].paragraphs[0].text = "Implemented Solution"
    for idx, (pr, rc, sl) in enumerate(SECTION_14["challenges_table"], start=1):
        r = ch_table.rows[idx]
        r.cells[0].paragraphs[0].text = pr
        r.cells[1].paragraphs[0].text = rc
        r.cells[2].paragraphs[0].text = sl
        style_docx_table_row(r, ch_widths, is_even=(idx % 2 == 0))
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 15
    h15 = doc.add_heading("15. Limitations and Future Work", level=1)
    for run in h15.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h15_1 = doc.add_heading("15.1 Limitations", level=2)
    for run in h15_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for idx, l in enumerate(SECTION_15["limitations"], start=1):
        p = doc.add_paragraph(f"{idx}. {l}")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15

    h15_2 = doc.add_heading("15.2 Future Work", level=2)
    for run in h15_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    for idx, fw in enumerate(SECTION_15["future_work"], start=1):
        p = doc.add_paragraph(f"{idx}. {fw}")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 16
    h16 = doc.add_heading("16. Conclusion", level=1)
    for run in h16.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    for para in SECTION_16["conclusion_text"].split("\n\n"):
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(6)

    # SECTION 17
    h17 = doc.add_heading("17. References", level=1)
    for run in h17.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    for idx, ref in enumerate(SECTION_17["references"], start=1):
        p = doc.add_paragraph(f"[{idx}] {ref}")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.10

    # SECTION 18
    h18 = doc.add_heading("18. Appendices", level=1)
    for run in h18.runs: run.font.color.rgb = RGBColor(30, 58, 138)
    
    h18_1 = doc.add_heading("Appendix A: Sample Institutional Demonstration Documents", level=2)
    for run in h18_1.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    p_apa = doc.add_paragraph(SECTION_18["appendix_a"])
    for run in p_apa.runs:
        run.font.name = "Courier New"
        run.font.size = Pt(8.5)

    h18_2 = doc.add_heading("Appendix B: SQLite Relational Database DDL Schema", level=2)
    for run in h18_2.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    p_apb = doc.add_paragraph(SECTION_18["appendix_b"])
    for run in p_apb.runs:
        run.font.name = "Courier New"
        run.font.size = Pt(8.5)

    h18_3 = doc.add_heading("Appendix C: Core Source Code Excerpts and Tool Modules", level=2)
    for run in h18_3.runs: run.font.color.rgb = RGBColor(37, 99, 235)
    apc_table = doc.add_table(rows=len(SECTION_18["appendix_c"]) + 1, cols=3)
    apc_widths = [Inches(1.5), Inches(2.2), Inches(3.3)]
    style_docx_table_header(apc_table.rows[0], apc_widths)
    apc_table.rows[0].cells[0].paragraphs[0].text = "Figure Reference"
    apc_table.rows[0].cells[1].paragraphs[0].text = "Source Module"
    apc_table.rows[0].cells[2].paragraphs[0].text = "Implementation Excerpt Description"
    for idx, (fig, mod, desc) in enumerate(SECTION_18["appendix_c"], start=1):
        r = apc_table.rows[idx]
        r.cells[0].paragraphs[0].text = fig
        r.cells[1].paragraphs[0].text = mod
        r.cells[2].paragraphs[0].text = desc
        style_docx_table_row(r, apc_widths, is_even=(idx % 2 == 0))

    # Save Word document
    doc.save(str(DOCX_PATH))
    print(f"Word Document successfully generated: {DOCX_PATH}")


# ==============================================================================
# BUILD ADOBE PDF (.PDF) DOCUMENT USING REPORTLAB
# ==============================================================================
def generate_pdf_report():
    print(f"Generating PDF Document: {PDF_PATH}...")

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        alignment=1,  # Center
        textColor=colors.HexColor("#1E3A8A"),
        spaceAfter=15
    )
    uni_style = ParagraphStyle(
        "CoverUni",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        alignment=1,
        textColor=colors.HexColor("#1E3A8A"),
        spaceAfter=4
    )
    prog_style = ParagraphStyle(
        "CoverProg",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        alignment=1,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=15
    )
    h1_style = ParagraphStyle(
        "ReportH1",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=18,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )
    h2_style = ParagraphStyle(
        "ReportH2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#2563EB"),
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=5
    )
    code_style = ParagraphStyle(
        "ReportCode",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#111827"),
        spaceAfter=4
    )
    table_hdr_style = ParagraphStyle(
        "TableHdr",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=colors.white
    )
    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=10.5,
        textColor=colors.HexColor("#1F2937")
    )

    story = []

    # PAGE 1: COVER
    story.append(Spacer(1, 25))
    story.append(Paragraph(PROJECT_METADATA["university"].upper(), uni_style))
    story.append(Paragraph(f"{PROJECT_METADATA['programme']} |<br/><b>FINAL YEAR - PROJECT REPORT</b>", prog_style))
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#1E3A8A"), spaceAfter=30))
    story.append(Paragraph(PROJECT_METADATA["title"], title_style))
    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#1E3A8A"), spaceAfter=40))

    meta_rows = [
        [Paragraph("<b>Submitted by:</b>", body_style), Paragraph(PROJECT_METADATA["student_name"], body_style)],
        [Paragraph("<b>URN :</b>", body_style), Paragraph(PROJECT_METADATA["urn"], body_style)],
        [Paragraph("<b>Programme :</b>", body_style), Paragraph(PROJECT_METADATA["programme"], body_style)],
        [Paragraph("<b>Project Type :</b>", body_style), Paragraph(PROJECT_METADATA["project_type"], body_style)],
        [Paragraph("<b>University :</b>", body_style), Paragraph(PROJECT_METADATA["university"], body_style)],
        [Paragraph("<b>Date :</b>", body_style), Paragraph(PROJECT_METADATA["date"], body_style)]
    ]
    meta_t = Table(meta_rows, colWidths=[150, 354])
    meta_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor("#F3F4F6")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(meta_t)
    story.append(PageBreak())

    # PAGE 2: TABLE OF CONTENTS
    story.append(Paragraph("Table of Contents", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=14))

    toc_items = [
        ("1. Abstract and Objectives", "3"),
        ("2. Introduction and Problem Statement", "4"),
        ("3. Literature Review and Related Work", "5"),
        ("4. Requirements and System Analysis", "7"),
        ("5. System Architecture and Technology Stack", "8"),
        ("6. LangGraph Workflow Design", "10"),
        ("7. Retrieval-Augmented Generation Pipeline", "12"),
        ("8. Structured Extraction and Prompt Design", "14"),
        ("9. Tool Calling and Database Integrations", "15"),
        ("10. Human-in-the-Loop Review, State Management and Session Handling", "18"),
        ("11. Frontend Design and User Experience", "19"),
        ("12. Implementation, Configuration and Deployment", "21"),
        ("13. Testing, Results and Evaluation", "22"),
        ("14. Challenges Faced and Solutions", "24"),
        ("15. Limitations and Future Work", "25"),
        ("16. Conclusion", "26"),
        ("17. References", "26"),
        ("18. Appendices", "27")
    ]
    toc_data = []
    for s_name, pg in toc_items:
        toc_data.append([
            Paragraph(f"<b>{s_name}</b>", body_style),
            Paragraph(f"<b>{pg}</b>", ParagraphStyle("TOCPg", parent=body_style, alignment=2, textColor=colors.HexColor("#1E3A8A")))
        ])
    toc_t = Table(toc_data, colWidths=[454, 50])
    toc_t.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(toc_t)
    story.append(PageBreak())

    # SECTION 1
    story.append(Paragraph("1. Abstract and Objectives", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("1.1 Abstract", h2_style))
    for p in SECTION_1["abstract"].split("\n\n"):
        story.append(Paragraph(p, body_style))
    
    story.append(Paragraph("1.2 Objectives", h2_style))
    for idx, obj in enumerate(SECTION_1["objectives"], start=1):
        story.append(Paragraph(f"<b>{idx}.</b> {obj}", body_style))

    story.append(Paragraph("1.3 Learning Outcomes Addressed", h2_style))
    lo_data = [[Paragraph(f"<b>{r[0]}</b>", table_hdr_style), Paragraph(f"<b>{r[1]}</b>", table_hdr_style)] if i == 0 else [Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style)] for i, r in enumerate(SECTION_1["learning_outcomes_table"])]
    lo_t = Table(lo_data, colWidths=[330, 174])
    lo_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(lo_t)
    story.append(Spacer(1, 14))

    # SECTION 2
    story.append(Paragraph("2. Introduction and Problem Statement", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("2.1 Background", h2_style))
    for p in SECTION_2["background"].split("\n\n"):
        story.append(Paragraph(p, body_style))

    story.append(Paragraph("2.2 Problem Statement", h2_style))
    for p in SECTION_2["problem_statement"].split("\n\n"):
        story.append(Paragraph(p, body_style))

    story.append(Paragraph("2.3 Scope and Assumptions", h2_style))
    for it in SECTION_2["scope_and_assumptions"]:
        story.append(Paragraph(f"• {it}", body_style))

    story.append(Paragraph("2.4 Contributions", h2_style))
    for idx, ct in enumerate(SECTION_2["contributions"], start=1):
        story.append(Paragraph(f"<b>{idx}.</b> {ct}", body_style))
    story.append(Spacer(1, 14))

    # SECTION 3
    story.append(Paragraph("3. Literature Review and Related Work", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("3.1 Retrieval-Augmented Generation", h2_style))
    story.append(Paragraph(SECTION_3["rag_review"], body_style))
    story.append(Paragraph("3.2 Academic Administration and Document Automation", h2_style))
    story.append(Paragraph(SECTION_3["summarization_review"], body_style))
    story.append(Paragraph("3.3 Tool Use and Language Agents", h2_style))
    story.append(Paragraph(SECTION_3["tool_use_review"], body_style))
    story.append(Paragraph("3.4 Human Oversight and Task Grounding", h2_style))
    story.append(Paragraph(SECTION_3["human_oversight_review"], body_style))
    story.append(Paragraph("3.5 Research Gap", h2_style))
    
    rg_data = [[Paragraph(f"<b>{val}</b>", table_hdr_style) for val in row] if idx == 0 else [Paragraph(val, table_cell_style) for val in row] for idx, row in enumerate(SECTION_3["research_gap_table"])]
    rg_t = Table(rg_data, colWidths=[120, 95, 95, 95, 99])
    rg_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(rg_t)
    story.append(Spacer(1, 14))

    # SECTION 4
    story.append(Paragraph("4. Requirements and System Analysis", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("4.1 Stakeholders and Use Cases", h2_style))
    sh_data = [[Paragraph(f"<b>{row[0]}</b>", table_hdr_style), Paragraph(f"<b>{row[1]}</b>", table_hdr_style)] if idx == 0 else [Paragraph(row[0], table_cell_style), Paragraph(row[1], table_cell_style)] for idx, row in enumerate(SECTION_4["stakeholders"])]
    sh_t = Table(sh_data, colWidths=[150, 354])
    sh_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(sh_t)

    story.append(Paragraph("4.2 Functional Requirements", h2_style))
    fr_data = [[Paragraph(f"<b>{row[0]}</b>", table_hdr_style), Paragraph(f"<b>{row[1]}</b>", table_hdr_style), Paragraph(f"<b>{row[2]}</b>", table_hdr_style)] if idx == 0 else [Paragraph(row[0], table_cell_style), Paragraph(row[1], table_cell_style), Paragraph(row[2], table_cell_style)] for idx, row in enumerate(SECTION_4["functional_requirements"])]
    fr_t = Table(fr_data, colWidths=[40, 314, 150])
    fr_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(fr_t)

    story.append(Paragraph("4.3 Non-Functional Requirements", h2_style))
    nfr_data = [[Paragraph("<b>Quality Attribute</b>", table_hdr_style), Paragraph("<b>Technical Specification</b>", table_hdr_style)]] + [[Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style)] for r in SECTION_4["non_functional_requirements"]]
    nfr_t = Table(nfr_data, colWidths=[140, 364])
    nfr_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(nfr_t)

    story.append(Paragraph("4.4 Constraints", h2_style))
    for c in SECTION_4["constraints"]:
        story.append(Paragraph(f"• {c}", body_style))
    story.append(Spacer(1, 14))

    # SECTION 5
    story.append(Paragraph("5. System Architecture and Technology Stack", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("5.1 Architectural Overview", h2_style))
    story.append(Paragraph(SECTION_5["architectural_overview"], body_style))
    
    t_data = [[Paragraph(f"<b>{r[0]}</b>", table_hdr_style), Paragraph(f"<b>{r[1]}</b>", table_hdr_style), Paragraph(f"<b>{r[2]}</b>", table_hdr_style)] if idx == 0 else [Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style)] for idx, r in enumerate(SECTION_5["tiers_table"])]
    t_table = Table(t_data, colWidths=[120, 160, 224])
    t_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(t_table)

    story.append(Paragraph("5.2 Technology Stack", h2_style))
    ts_data = [[Paragraph(f"<b>{r[0]}</b>", table_hdr_style), Paragraph(f"<b>{r[1]}</b>", table_hdr_style), Paragraph(f"<b>{r[2]}</b>", table_hdr_style), Paragraph(f"<b>{r[3]}</b>", table_hdr_style)] if idx == 0 else [Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style), Paragraph(r[3], table_cell_style)] for idx, r in enumerate(SECTION_5["tech_stack_table"])]
    ts_t = Table(ts_data, colWidths=[100, 80, 124, 200])
    ts_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(ts_t)

    story.append(Paragraph("5.3 Project Structure", h2_style))
    for line in SECTION_5["project_structure_text"].split("\n"):
        story.append(Paragraph(line.replace(" ", "&nbsp;"), code_style))
    story.append(Spacer(1, 14))

    # SECTION 6
    story.append(Paragraph("6. LangGraph Workflow Design", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("6.1 Why a Graph", h2_style))
    for p in SECTION_6["why_graph"].split("\n\n"):
        story.append(Paragraph(p, body_style))

    story.append(Paragraph("6.2 Shared State", h2_style))
    st_data = [[Paragraph(f"<b>{r[0]}</b>", table_hdr_style), Paragraph(f"<b>{r[1]}</b>", table_hdr_style), Paragraph(f"<b>{r[2]}</b>", table_hdr_style)] if idx == 0 else [Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style)] for idx, r in enumerate(SECTION_6["shared_state_table"])]
    st_t = Table(st_data, colWidths=[110, 170, 224])
    st_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(st_t)

    story.append(Paragraph("6.3 Nodes", h2_style))
    n_data = [[Paragraph(f"<b>{r[0]}</b>", table_hdr_style), Paragraph(f"<b>{r[1]}</b>", table_hdr_style), Paragraph(f"<b>{r[2]}</b>", table_hdr_style), Paragraph(f"<b>{r[3]}</b>", table_hdr_style)] if idx == 0 else [Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style), Paragraph(r[3], table_cell_style)] for idx, r in enumerate(SECTION_6["nodes_table"])]
    n_t = Table(n_data, colWidths=[90, 190, 114, 110])
    n_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(n_t)

    story.append(Paragraph("6.4 Routing Logic", h2_style))
    for p in SECTION_6["routing_logic"].split("\n\n"):
        story.append(Paragraph(p, body_style))
    story.append(Spacer(1, 14))

    # SECTION 7
    story.append(Paragraph("7. Retrieval-Augmented Generation Pipeline", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("7.1 Knowledge Base", h2_style))
    story.append(Paragraph(SECTION_7["knowledge_base"], body_style))
    story.append(Paragraph("7.2 Ingestion & Document Processing", h2_style))
    for p in SECTION_7["ingestion"].split("\n"):
        story.append(Paragraph(p, body_style))
    story.append(Paragraph("7.3 Semantic Embeddings & ChromaDB", h2_style))
    story.append(Paragraph(SECTION_7["embeddings_and_chroma"], body_style))
    story.append(Paragraph("7.4 Retrieval Strategies & Relevance Thresholding", h2_style))
    story.append(Paragraph(SECTION_7["retrieval_strategies"], body_style))
    story.append(Paragraph("7.5 Worked Example", h2_style))
    for p in SECTION_7["worked_example"].split("\n"):
        story.append(Paragraph(p, body_style))
    story.append(Paragraph("7.6 Limitations of the Retrieval Component", h2_style))
    story.append(Paragraph(SECTION_7["retrieval_limitations"], body_style))
    story.append(Spacer(1, 14))

    # SECTION 8
    story.append(Paragraph("8. Structured Extraction and Prompt Design", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("8.1 Typed Schemas", h2_style))
    sc_data = [[Paragraph("<b>Entity</b>", table_hdr_style), Paragraph("<b>Schema Fields</b>", table_hdr_style), Paragraph("<b>Validation & Target</b>", table_hdr_style)]] + [[Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style)] for r in SECTION_8["schemas"]]
    sc_t = Table(sc_data, colWidths=[90, 240, 174])
    sc_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(sc_t)

    story.append(Paragraph("8.2 System Prompts and Grounding", h2_style))
    for p in SECTION_8["prompts_text"].split("\n\n"):
        story.append(Paragraph(p, body_style))

    story.append(Paragraph("8.3 Defensive Normalization & Date Parsing", h2_style))
    for p in SECTION_8["normalization"].split("\n"):
        story.append(Paragraph(p, body_style))
    story.append(Spacer(1, 14))

    # SECTION 9
    story.append(Paragraph("9. Tool Calling and Database Integrations", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("9.1 The 8 Tools Detailed Specification", h2_style))
    tl_data = [[Paragraph(f"<b>{r[0]}</b>", table_hdr_style), Paragraph(f"<b>{r[1]}</b>", table_hdr_style), Paragraph(f"<b>{r[2]}</b>", table_hdr_style), Paragraph(f"<b>{r[3]}</b>", table_hdr_style)] if idx == 0 else [Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style), Paragraph(r[3], table_cell_style)] for idx, r in enumerate(SECTION_9["tools_table"])]
    tl_t = Table(tl_data, colWidths=[120, 120, 114, 150])
    tl_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(tl_t)

    story.append(Paragraph("9.2 SQLite Database Layer & Schema", h2_style))
    story.append(Paragraph(SECTION_9["database_architecture"], body_style))
    story.append(Paragraph("9.3 Date Math Engine", h2_style))
    story.append(Paragraph(SECTION_9["date_math_engine"], body_style))
    story.append(Paragraph("9.4 ReportLab PDF Engine", h2_style))
    story.append(Paragraph(SECTION_9["reportlab_engine"], body_style))
    story.append(Paragraph("9.5 Security Considerations", h2_style))
    for it in SECTION_9["security_considerations"]:
        story.append(Paragraph(f"• {it}", body_style))
    story.append(Spacer(1, 14))

    # SECTION 10
    story.append(Paragraph("10. Human-in-the-Loop Review, State Management and Session Handling", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("10.1 The Review Flow", h2_style))
    story.append(Paragraph(SECTION_10["review_flow"], body_style))
    story.append(Paragraph("10.2 State Persistence across Sessions", h2_style))
    story.append(Paragraph(SECTION_10["state_persistence"], body_style))
    story.append(Paragraph("10.3 Tool Execution Transparency", h2_style))
    story.append(Paragraph(SECTION_10["transparency"], body_style))
    story.append(Paragraph("10.4 Error Handling & Defensive Recovery", h2_style))
    eh_data = [[Paragraph("<b>Operational Scenario</b>", table_hdr_style), Paragraph("<b>Defensive Handling Mechanism</b>", table_hdr_style)]] + [[Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style)] for r in SECTION_10["error_handling"]]
    eh_t = Table(eh_data, colWidths=[150, 354])
    eh_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(eh_t)
    story.append(Spacer(1, 14))

    # SECTION 11
    story.append(Paragraph("11. Frontend Design and User Experience", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("11.1 Design Goals", h2_style))
    for p in SECTION_11["design_goals"].split("\n"):
        story.append(Paragraph(p, body_style))
    story.append(Paragraph("11.2 Dashboard Navigation & Views", h2_style))
    scs_data = [[Paragraph(f"<b>{r[0]}</b>", table_hdr_style), Paragraph(f"<b>{r[1]}</b>", table_hdr_style), Paragraph(f"<b>{r[2]}</b>", table_hdr_style)] if idx == 0 else [Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style)] for idx, r in enumerate(SECTION_11["screens_table"])]
    scs_t = Table(scs_data, colWidths=[110, 210, 184])
    scs_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(scs_t)
    story.append(Paragraph("11.3 Design Decisions", h2_style))
    story.append(Paragraph(SECTION_11["design_decisions"], body_style))
    story.append(Spacer(1, 14))

    # SECTION 12
    story.append(Paragraph("12. Implementation, Configuration and Deployment", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("12.1 Installation", h2_style))
    for p in SECTION_12["installation_steps"].split("\n\n"):
        story.append(Paragraph(p, body_style))
    story.append(Paragraph("12.2 Configuration (.env)", h2_style))
    cfg_data = [[Paragraph(f"<b>{r[0]}</b>", table_hdr_style), Paragraph(f"<b>{r[1]}</b>", table_hdr_style), Paragraph(f"<b>{r[2]}</b>", table_hdr_style)] if idx == 0 else [Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style)] for idx, r in enumerate(SECTION_12["configuration_table"])]
    cfg_t = Table(cfg_data, colWidths=[150, 120, 234])
    cfg_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(cfg_t)
    story.append(Spacer(1, 14))

    # SECTION 13
    story.append(Paragraph("13. Testing, Results and Evaluation", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("13.1 Test Setup & Sample Datasets", h2_style))
    for p in SECTION_13["test_setup"].split("\n\n"):
        story.append(Paragraph(p, body_style))
    story.append(Paragraph("13.2 Functional Test Cases", h2_style))
    tc_data = [[Paragraph(f"<b>{r[0]}</b>", table_hdr_style), Paragraph(f"<b>{r[1]}</b>", table_hdr_style), Paragraph(f"<b>{r[2]}</b>", table_hdr_style), Paragraph(f"<b>{r[3]}</b>", table_hdr_style)] if idx == 0 else [Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style), Paragraph(r[3], table_cell_style)] for idx, r in enumerate(SECTION_13["functional_test_cases"])]
    tc_t = Table(tc_data, colWidths=[35, 145, 164, 160])
    tc_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(tc_t)

    story.append(Paragraph("13.3 Performance Observations", h2_style))
    pf_data = [[Paragraph("<b>Component / Workflow Step</b>", table_hdr_style), Paragraph("<b>Execution Time</b>", table_hdr_style), Paragraph("<b>Performance Observations</b>", table_hdr_style)]] + [[Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style)] for r in SECTION_13["performance_table"]]
    pf_t = Table(pf_data, colWidths=[180, 120, 204])
    pf_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(pf_t)

    story.append(Paragraph("13.4 Quantitative Evaluation Benchmark Results", h2_style))
    bm_data = [[Paragraph("<b>Evaluation Metric</b>", table_hdr_style), Paragraph("<b>Target Threshold</b>", table_hdr_style), Paragraph("<b>Measured Result</b>", table_hdr_style), Paragraph("<b>Validation Status</b>", table_hdr_style)]] + [[Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style), Paragraph(r[3], table_cell_style)] for r in SECTION_13["evaluation_benchmark_table"]]
    bm_t = Table(bm_data, colWidths=[150, 110, 134, 110])
    bm_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(bm_t)
    story.append(Spacer(1, 14))

    # SECTION 14
    story.append(Paragraph("14. Challenges Faced and Solutions", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    ch_data = [[Paragraph("<b>Engineering Challenge</b>", table_hdr_style), Paragraph("<b>Root Cause Analysis</b>", table_hdr_style), Paragraph("<b>Implemented Solution</b>", table_hdr_style)]] + [[Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style)] for r in SECTION_14["challenges_table"]]
    ch_t = Table(ch_data, colWidths=[130, 180, 194])
    ch_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(ch_t)
    story.append(Spacer(1, 14))

    # SECTION 15
    story.append(Paragraph("15. Limitations and Future Work", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("15.1 Limitations", h2_style))
    for idx, l in enumerate(SECTION_15["limitations"], start=1):
        story.append(Paragraph(f"<b>{idx}.</b> {l}", body_style))
    story.append(Paragraph("15.2 Future Work", h2_style))
    for idx, fw in enumerate(SECTION_15["future_work"], start=1):
        story.append(Paragraph(f"<b>{idx}.</b> {fw}", body_style))
    story.append(Spacer(1, 14))

    # SECTION 16
    story.append(Paragraph("16. Conclusion", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    for p in SECTION_16["conclusion_text"].split("\n\n"):
        story.append(Paragraph(p, body_style))
    story.append(Spacer(1, 14))

    # SECTION 17
    story.append(Paragraph("17. References", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    for idx, ref in enumerate(SECTION_17["references"], start=1):
        story.append(Paragraph(f"[{idx}] {ref}", ParagraphStyle("RefStyle", parent=body_style, fontSize=8, leading=11)))
    story.append(Spacer(1, 14))

    # SECTION 18
    story.append(Paragraph("18. Appendices", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3B82F6"), spaceAfter=10))
    story.append(Paragraph("Appendix A: Sample Institutional Demonstration Documents", h2_style))
    for line in SECTION_18["appendix_a"].split("\n"):
        story.append(Paragraph(line.replace(" ", "&nbsp;"), code_style))
    story.append(Paragraph("Appendix B: SQLite Relational Database DDL Schema", h2_style))
    for line in SECTION_18["appendix_b"].split("\n"):
        story.append(Paragraph(line.replace(" ", "&nbsp;"), code_style))
    story.append(Paragraph("Appendix C: Core Source Code Excerpts and Tool Modules", h2_style))
    apc_data = [[Paragraph("<b>Figure Reference</b>", table_hdr_style), Paragraph("<b>Source Module</b>", table_hdr_style), Paragraph("<b>Implementation Description</b>", table_hdr_style)]] + [[Paragraph(r[0], table_cell_style), Paragraph(r[1], table_cell_style), Paragraph(r[2], table_cell_style)] for r in SECTION_18["appendix_c"]]
    apc_t = Table(apc_data, colWidths=[100, 140, 264])
    apc_t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(apc_t)

    # Build PDF with NumberedCanvas
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF Document successfully generated: {PDF_PATH}")


# ==============================================================================
# MAIN RUNNER
# ==============================================================================
if __name__ == "__main__":
    generate_docx_report()
    generate_pdf_report()

    # Also copy both files to reports/ directory for easy access
    reports_dir = OUTPUT_DIR / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    import shutil
    shutil.copy2(str(DOCX_PATH), str(reports_dir / "LifeOps_AI_Project_Report.docx"))
    shutil.copy2(str(PDF_PATH), str(reports_dir / "LifeOps_AI_Project_Report.pdf"))
    print("\n[SUCCESS] Both DOCX and PDF project reports generated and copied to workspace root and reports/ folder.")

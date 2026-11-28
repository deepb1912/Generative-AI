"""Generates sample academic demonstration documents for LifeOps AI."""

from typing import Dict
import pymupdf


def generate_sample_documents() -> Dict[str, bytes]:
    """Generates the three required sample documents for project evaluation."""
    docs = {}

    # 1. Examination Timetable PDF
    doc1 = pymupdf.open()
    page1 = doc1.new_page()
    page1.insert_text(
        (50, 60),
        "APEX INSTITUTE OF TECHNOLOGY & SCIENCE\n"
        "OFFICE OF THE CONTROLLER OF EXAMINATIONS\n"
        "END-SEMESTER EXAMINATION TIMETABLE - FALL 2026\n\n"
        "Branch: Computer Science & Artificial Intelligence (Semester 7)\n\n"
        "Schedule:\n"
        "1. Subject: CS401 Advanced Generative AI & Deep Learning\n"
        "   - Date: 18 December 2026 (Friday)\n"
        "   - Time: 10:00 AM - 1:00 PM\n"
        "   - Venue: Examination Hall B, Ground Floor\n\n"
        "2. Subject: CS402 Cloud Computing & Distributed Systems\n"
        "   - Date: 15 December 2026 (Tuesday)\n"
        "   - Time: 10:00 AM - 1:00 PM\n"
        "   - Venue: Examination Hall B, Ground Floor\n\n"
        "3. Subject: CS403 Database Systems & Big Data Architecture\n"
        "   - Date: 12 December 2026 (Saturday)\n"
        "   - Time: 2:00 PM - 5:00 PM\n"
        "   - Venue: Main Auditorium\n\n"
        "Instructions to Candidates:\n"
        "- Hall tickets must be collected from the department office by 5 December 2026.\n"
        "- Electronic calculators and mobile phones are strictly prohibited in the exam hall.\n"
        "- Students must report 15 minutes prior to the scheduled exam commencement.",
        fontsize=11
    )
    docs["Examination_Timetable.pdf"] = doc1.tobytes()
    doc1.close()

    # 2. College Fee Circular PDF
    doc2 = pymupdf.open()
    page2 = doc2.new_page()
    page2.insert_text(
        (50, 60),
        "APEX INSTITUTE OF TECHNOLOGY & SCIENCE\n"
        "FINANCE & ACCOUNTS DEPARTMENT - CIRCULAR NO: FIN/2026/04\n"
        "Subject: Payment of Even Semester Tuition and Laboratory Fees (2026-2027)\n\n"
        "Date of Notice: 01 November 2026\n\n"
        "Fee Breakdown:\n"
        "1. Academic Tuition Fee: $3,200\n"
        "2. Advanced AI & Compute Laboratory Access: $350\n"
        "3. Library & Digital Resources Fee: $150\n"
        "Total Semester Fee Payable: $3,700\n\n"
        "Important Deadlines:\n"
        "- Standard payment window: 01 November 2026 to 30 November 2026.\n"
        "- Final cutoff with late clearance charge ($50): 07 December 2026.\n\n"
        "Payment Modes:\n"
        "- Online via student administration ERP portal (Net Banking / Credit Card / UPI).\n"
        "- Demand Draft drawn in favor of 'Apex Institute of Technology' payable at State Bank.",
        fontsize=11
    )
    docs["College_Fee_Circular.pdf"] = doc2.tobytes()
    doc2.close()

    # 3. Assignment and Internship Notice PDF
    doc3 = pymupdf.open()
    page3 = doc3.new_page()
    page3.insert_text(
        (50, 60),
        "APEX INSTITUTE OF TECHNOLOGY & SCIENCE\n"
        "DEPARTMENT OF COMPUTER SCIENCE & CAREER DEVELOPMENT CELL\n\n"
        "NOTICE 1: COURSE ASSIGNMENT SUBMISSION DEADLINE\n"
        "Subject: CS401 Generative AI Project Implementation\n"
        "- Submission Deadline: 20 November 2026 at 11:59 PM.\n"
        "- Deliverables: GitHub repository URL, architecture design document, and video demo.\n"
        "- Late submissions: Deduction of 5 marks per day past the deadline.\n\n"
        "NOTICE 2: GOOGLE BRAIN / INDUSTRY RESEARCH INTERNSHIP PROGRAM\n"
        "Internship Period: January 2027 to June 2027 (6 Months)\n"
        "Application Deadline: 28 November 2026.\n\n"
        "Eligibility Criteria:\n"
        "1. Minimum CGPA of 7.5 or above without active backlogs.\n"
        "2. Demonstrated experience in Python, PyTorch, LangChain, or RAG systems.\n"
        "3. Required Documents: Updated Resume, Statement of Purpose (SOP), and Grade Card.\n"
        "Submission: Upload your portfolio to the college placement portal.",
        fontsize=11
    )
    docs["Assignment_and_Internship_Notice.pdf"] = doc3.tobytes()
    doc3.close()

    return docs

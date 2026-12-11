
import os
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    send_from_directory,
    abort
)

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)


# =====================================================
# 1. APPLICATION CONFIGURATION
# =====================================================

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "secureaudit.db"
REPORT_FOLDER = BASE_DIR / "reports"

REPORT_FOLDER.mkdir(exist_ok=True)

app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024


# =====================================================
# 2. RISK SCORING
# =====================================================

SEVERITY_SCORES = {
    "Critical": 10,
    "High": 8,
    "Medium": 5,
    "Low": 2
}


def calculate_risk(severity):
    """Return the simplified educational risk score."""

    score = SEVERITY_SCORES.get(severity)

    if score is None:
        raise ValueError("Invalid severity level.")

    if score >= 9:
        risk_level = "Critical"
    elif score >= 7:
        risk_level = "High"
    elif score >= 4:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return score, risk_level


# =====================================================
# 3. DATABASE CONNECTION
# =====================================================

def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# =====================================================
# 4. DATABASE INITIALIZATION
# =====================================================

def initialize_database():

    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_name TEXT NOT NULL,
            assessment_date TEXT NOT NULL,
            scope TEXT NOT NULL,
            created_at TEXT NOT NULL,
            report_filename TEXT
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS findings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            assessment_id INTEGER NOT NULL,
            finding_title TEXT NOT NULL,
            description TEXT NOT NULL,
            severity TEXT NOT NULL,
            risk_score INTEGER NOT NULL,
            risk_level TEXT NOT NULL,
            recommendation TEXT NOT NULL,

            FOREIGN KEY (assessment_id)
            REFERENCES assessments(id)
            ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()


# =====================================================
# 5. PDF REPORT GENERATION
# =====================================================

def generate_pdf(assessment, finding):

    filename = f"SecureAudit_Report_{uuid.uuid4().hex[:12]}.pdf"
    filepath = REPORT_FOLDER / filename

    document = SimpleDocTemplate(
        str(filepath),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "SecureAuditTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=28,
        textColor=colors.HexColor("#012438"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "SecureAuditSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#527080"),
        alignment=TA_CENTER,
        spaceAfter=18
    )

    heading_style = ParagraphStyle(
        "SecureAuditHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=18,
        textColor=colors.HexColor("#012438"),
        spaceBefore=16,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "SecureAuditBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=15,
        textColor=colors.HexColor("#243D4A")
    )

    small_style = ParagraphStyle(
        "SecureAuditSmall",
        parent=body_style,
        fontSize=8,
        leading=12
    )

    story = []

    # Report heading

    story.append(
        Paragraph("SECUREAUDIT", title_style)
    )

    story.append(
        Paragraph(
            "SECURITY ASSESSMENT REPORT",
            subtitle_style
        )
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#F16F1B"),
            spaceAfter=15
        )
    )

    # Report metadata

    story.append(
        Paragraph("1. ASSESSMENT OVERVIEW", heading_style)
    )

    overview_data = [
        ["System / Application", escape(assessment["system_name"])],
        ["Assessment Date", escape(assessment["assessment_date"])],
        ["Report Generated", datetime.now().strftime("%d %B %Y, %I:%M %p")],
        ["Assessment Scope", Paragraph(
            escape(assessment["scope"]), body_style
        )]
    ]

    overview_table = Table(
        overview_data,
        colWidths=[48 * mm, 112 * mm]
    )

    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1),
         colors.HexColor("#E8F4F8")),
        ("TEXTCOLOR", (0, 0), (0, -1),
         colors.HexColor("#012438")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4,
         colors.HexColor("#C8DCE4")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(overview_table)

    # Executive summary

    story.append(
        Paragraph("2. EXECUTIVE SUMMARY", heading_style)
    )

    summary_text = (
        f"The assessment recorded one security finding with a "
        f"{finding['severity']} severity classification. "
        f"The calculated risk score is "
        f"{finding['risk_score']}/10, classified as "
        f"{finding['risk_level']} under the project's simplified "
        f"educational scoring model."
    )

    story.append(
        Paragraph(escape(summary_text), body_style)
    )

    # Finding details

    story.append(
        Paragraph("3. SECURITY FINDING", heading_style)
    )

    finding_data = [
        ["Finding Title", Paragraph(
            escape(finding["finding_title"]), body_style
        )],
        ["Description", Paragraph(
            escape(finding["description"]), body_style
        )],
        ["Severity", escape(finding["severity"])],
        ["Risk Score", f"{finding['risk_score']} / 10"],
        ["Risk Classification", escape(finding["risk_level"])]
    ]

    finding_table = Table(
        finding_data,
        colWidths=[48 * mm, 112 * mm]
    )

    finding_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1),
         colors.HexColor("#E8F4F8")),
        ("TEXTCOLOR", (0, 0), (0, -1),
         colors.HexColor("#012438")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4,
         colors.HexColor("#C8DCE4")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(finding_table)

    # Recommendation

    story.append(
        Paragraph("4. REMEDIATION RECOMMENDATION", heading_style)
    )

    story.append(
        Paragraph(
            escape(finding["recommendation"]),
            body_style
        )
    )

    # Conclusion

    story.append(
        Paragraph("5. CONCLUSION", heading_style)
    )

    story.append(
        Paragraph(
            "The identified finding should be reviewed and addressed "
            "according to its severity. A follow-up assessment is "
            "recommended after remediation to verify the effectiveness "
            "of the corrective measures.",
            body_style
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        HRFlowable(
            width="100%",
            thickness=0.6,
            color=colors.HexColor("#C8DCE4")
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            "Generated by SecureAudit - Security Assessment "
            "Report Generator. This report reflects user-entered "
            "assessment information and a simplified educational "
            "risk model. It is not a certification or an automated "
            "vulnerability scan.",
            small_style
        )
    )

    document.build(story)

    return filename


# =====================================================
# 6. HOME PAGE
# =====================================================

@app.route("/")
def home():

    connection = get_db_connection()

    assessments = connection.execute("""
        SELECT
            assessments.*,
            findings.finding_title,
            findings.severity,
            findings.risk_score,
            findings.risk_level
        FROM assessments
        LEFT JOIN findings
            ON assessments.id = findings.assessment_id
        ORDER BY assessments.id DESC
    """).fetchall()

    total_assessments = connection.execute("""
        SELECT COUNT(*) FROM assessments
    """).fetchone()[0]

    total_findings = connection.execute("""
        SELECT COUNT(*) FROM findings
    """).fetchone()[0]

    connection.close()

    return render_template(
        "index.html",
        assessments=assessments,
        total_assessments=total_assessments,
        total_findings=total_findings,
        success=request.args.get("success")
    )


# =====================================================
# 7. SUBMIT ASSESSMENT
# =====================================================

@app.route("/submit", methods=["POST"])
def submit_assessment():

    system_name = request.form.get(
        "system_name", ""
    ).strip()

    assessment_date = request.form.get(
        "assessment_date", ""
    ).strip()

    scope = request.form.get(
        "scope", ""
    ).strip()

    finding_title = request.form.get(
        "finding_title", ""
    ).strip()

    description = request.form.get(
        "description", ""
    ).strip()

    severity = request.form.get(
        "severity", ""
    ).strip()

    recommendation = request.form.get(
        "recommendation", ""
    ).strip()

    required_fields = [
        system_name,
        assessment_date,
        scope,
        finding_title,
        description,
        severity,
        recommendation
    ]

    if not all(required_fields):
        return "All assessment fields are required.", 400

    if severity not in SEVERITY_SCORES:
        return "Invalid severity level.", 400

    try:
        datetime.strptime(assessment_date, "%Y-%m-%d")
    except ValueError:
        return "Invalid assessment date.", 400

    try:
        risk_score, risk_level = calculate_risk(severity)

        connection = get_db_connection()

        cursor = connection.execute("""
            INSERT INTO assessments (
                system_name,
                assessment_date,
                scope,
                created_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            system_name,
            assessment_date,
            scope,
            datetime.now().isoformat(timespec="seconds")
        ))

        assessment_id = cursor.lastrowid

        connection.execute("""
            INSERT INTO findings (
                assessment_id,
                finding_title,
                description,
                severity,
                risk_score,
                risk_level,
                recommendation
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            assessment_id,
            finding_title,
            description,
            severity,
            risk_score,
            risk_level,
            recommendation
        ))

        connection.commit()

        assessment = connection.execute("""
            SELECT * FROM assessments WHERE id = ?
        """, (assessment_id,)).fetchone()

        finding = connection.execute("""
            SELECT * FROM findings WHERE assessment_id = ?
        """, (assessment_id,)).fetchone()

        # Generate the PDF report

        try:
            filename = generate_pdf(assessment, finding)

            connection.execute("""
                UPDATE assessments
                SET report_filename = ?
                WHERE id = ?
            """, (filename, assessment_id))

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

        return redirect(url_for("home", success="1"))

    except Exception as error:
        app.logger.exception("Assessment submission failed")
        return (
            "Unable to process the assessment. "
            "Check the server terminal for details.",
            500
        )


# =====================================================
# 8. DOWNLOAD PDF REPORT
# =====================================================

@app.route("/download/<int:assessment_id>")
def download_report(assessment_id):

    connection = get_db_connection()

    assessment = connection.execute("""
        SELECT * FROM assessments WHERE id = ?
    """, (assessment_id,)).fetchone()

    if assessment is None:
        connection.close()
        abort(404)

    filename = assessment["report_filename"]

    if not filename:
        connection.close()
        abort(404)

    connection.close()

    filepath = REPORT_FOLDER / filename

    if not filepath.is_file():
        abort(404)

    return send_from_directory(
        REPORT_FOLDER,
        filename,
        as_attachment=True,
        download_name=f"SecureAudit_Report_{assessment_id}.pdf"
    )


# =====================================================
# 9. VIEW ASSESSMENT DETAILS
# =====================================================

@app.route("/assessment/<int:assessment_id>")
def view_assessment(assessment_id):

    connection = get_db_connection()

    assessment = connection.execute("""
        SELECT * FROM assessments WHERE id = ?
    """, (assessment_id,)).fetchone()

    finding = connection.execute("""
        SELECT * FROM findings WHERE assessment_id = ?
    """, (assessment_id,)).fetchone()

    connection.close()

    if assessment is None:
        abort(404)

    return {
        "assessment": dict(assessment),
        "finding": dict(finding) if finding else None
    }


# =====================================================
# 10. APPLICATION STARTUP
# =====================================================

initialize_database()


if __name__ == "__main__":
    app.run(debug=True)

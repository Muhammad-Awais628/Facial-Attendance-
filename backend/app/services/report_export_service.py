from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
)
from reportlab.lib.styles import getSampleStyleSheet


def create_excel_report(reports: list[dict]) -> BytesIO:

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Attendance Report"

    headers = [
        "Registration Number",
        "Student Name",
        "Email",
        "Course Code",
        "Course Name",
        "Section",
        "Academic Term",
        "Total Sessions",
        "Present",
        "Late",
        "Absent",
        "Excused",
        "Attendance %",
        "Threshold %",
        "Result",
    ]

    sheet.append(headers)

    for report in reports:
        sheet.append([
            report["registration_number"],
            report["student_name"],
            report["email"],
            report["course_code"],
            report["course_name"],
            report["section"],
            report["academic_term"],
            report["total_sessions"],
            report["present"],
            report["late"],
            report["absent"],
            report["excused"],
            report["attendance_percentage"],
            report["attendance_threshold"],
            (
                "Below Threshold"
                if report["below_threshold"]
                else "Satisfactory"
            ),
        ])

    header_fill = PatternFill(
        fill_type="solid",
        fgColor="1F4E78",
    )

    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
        )

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    for column in sheet.columns:
        letter = column[0].column_letter
        max_length = max(
            len(str(cell.value or ""))
            for cell in column
        )
        sheet.column_dimensions[letter].width = min(
            max_length + 3,
            35,
        )

    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    return output


def create_pdf_report(reports: list[dict]) -> BytesIO:

    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=landscape(A4),
        rightMargin=20,
        leftMargin=20,
        topMargin=25,
        bottomMargin=25,
    )

    styles = getSampleStyleSheet()

    elements = [
        Paragraph(
            "FaceAttend - Attendance Report",
            styles["Title"],
        ),
        Spacer(1, 15),
    ]

    data = [[
        "Registration",
        "Student",
        "Course",
        "Section",
        "Sessions",
        "Present",
        "Late",
        "Absent",
        "Excused",
        "Attendance",
        "Threshold",
        "Result",
    ]]

    for report in reports:
        data.append([
            report["registration_number"],
            report["student_name"],
            report["course_code"],
            report["section"],
            str(report["total_sessions"]),
            str(report["present"]),
            str(report["late"]),
            str(report["absent"]),
            str(report["excused"]),
            f'{report["attendance_percentage"]:.2f}%',
            f'{report["attendance_threshold"]:.2f}%',
            (
                "Below"
                if report["below_threshold"]
                else "Satisfactory"
            ),
        ])

    table = Table(data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        (
            "ROWBACKGROUNDS",
            (0, 1),
            (-1, -1),
            [colors.white, colors.HexColor("#F2F6FA")],
        ),
    ]))

    elements.append(table)
    document.build(elements)

    output.seek(0)
    return output
from celery_worker import celery_app

from mail import send_email
from datetime import datetime,timedelta
import time
from controllers.database import db
from controllers.models import (
    Student,
    Company,
    PlacementDrive,
    Application,
    User
)
import os
import csv

@celery_app.task(name="send_remainder_email")
def send_remainder_email():

    drives = PlacementDrive.query.all()
    print(f"Found {len(drives)} drives")

    reminder_count = 0

    for drive in drives:

        company = Company.query.get(drive.company_id)

        eligible_branches = [
            branch.strip().lower()
            for branch in drive.eligible_branches.split(",")
        ]

        print(f"\nDrive: {drive.job_title}")
        print(f"Eligible Branches: {eligible_branches}")

        students = Student.query.filter(
            Student.cgpa >= drive.min_cgpa,
            Student.status == "Active"
        ).all()

        print(f"Eligible by CGPA: {len(students)} students")

        for student in students:

            print(f"Checking {student.full_name} ({student.branch}, {student.cgpa})")

            if student.branch.lower() not in eligible_branches:
                print(" -> Skipped (Branch not eligible)")
                continue

            already_applied = Application.query.filter_by(
                student_id=student.id,
                drive_id=drive.id,
            ).first()

            if already_applied:
                print(" -> Skipped (Already applied)")
                continue

            print(f" -> Sending to {student.user.email}")

            html = f"""
            <html>
            <body>
                <h2>Placement Application Reminder</h2>

                <p>Hi <b>{student.full_name}</b>,</p>

                <p>You are eligible for the following placement drive but haven't applied yet.</p>

                <table cellpadding="6" cellspacing="0" border="1">
                    <tr><td><b>Company</b></td><td>{company.name}</td></tr>
                    <tr><td><b>Role</b></td><td>{drive.job_title}</td></tr>
                    <tr><td><b>Package</b></td><td>{drive.package} LPA</td></tr>
                    <tr><td><b>Location</b></td><td>{drive.location}</td></tr>
                    <tr><td><b>Deadline</b></td><td>{drive.deadline.strftime("%d %b %Y %I:%M %p")}</td></tr>
                </table>

                <br>

                <p>Please log in to the Placement Portal and apply before the deadline.</p>

                <p>
                    Regards,<br>
                    <b>Placement Portal</b>
                </p>
            </body>
            </html>
            """

            try:
                send_email(
                    "no-reply@placementportal.com",
                    student.user.email,
                    f"Reminder: {company.name} - {drive.job_title}",
                    html,
                    html=True,
                )

                reminder_count += 1
                print(" -> Email sent")

            except Exception as e:
                print(f" -> Email failed: {e}")

    return f"Sent {reminder_count} reminder emails."


@celery_app.task(name="send_monthly_report_email")
def send_monthly_report_email():

    today = datetime.utcnow()

    start_of_month = datetime(today.year, today.month, 1)

    if today.month == 12:
        next_month = datetime(today.year + 1, 1, 1)
    else:
        next_month = datetime(today.year, today.month + 1, 1)

    # Statistics
    total_students = Student.query.count()

    total_companies = Company.query.count()

    drives_conducted = PlacementDrive.query.filter(
        PlacementDrive.created_at >= start_of_month,
        PlacementDrive.created_at < next_month
    ).count()

    total_applications = Application.query.filter(
        Application.applied_at >= start_of_month,
        Application.applied_at < next_month
    ).count()

    selected_students = Application.query.filter(
        Application.status == "selected",
        Application.applied_at >= start_of_month,
        Application.applied_at < next_month
    ).count()

    placement_rate = (
        round((selected_students / total_students) * 100, 2)
        if total_students > 0 else 0
    )

    html = f"""
    <html>
    <body>
        <h2>Monthly Placement Report</h2>

        <p><b>Month:</b> {today.strftime("%B %Y")}</p>

        <table border="1" cellpadding="8" cellspacing="0">
            <tr>
                <th>Metric</th>
                <th>Value</th>
            </tr>

            <tr>
                <td>Total Students</td>
                <td>{total_students}</td>
            </tr>

            <tr>
                <td>Total Companies</td>
                <td>{total_companies}</td>
            </tr>

            <tr>
                <td>Drives Conducted</td>
                <td>{drives_conducted}</td>
            </tr>

            <tr>
                <td>Applications</td>
                <td>{total_applications}</td>
            </tr>

            <tr>
                <td>Students Selected</td>
                <td>{selected_students}</td>
            </tr>

            <tr>
                <td>Placement Rate</td>
                <td>{placement_rate}%</td>
            </tr>
        </table>

        <br>

        <p>
            This is an automatically generated monthly report from the
            Placement Portal.
        </p>

    </body>
    </html>
    """

    # Send to all admin users
    admins = (
        User.query.join(User.roles)
        .filter_by(name="admin")
        .all()
    )

    for admin in admins:
        send_email(
            "no-reply@placementportal.com",
            admin.email,
            f"Monthly Placement Report - {today.strftime('%B %Y')}",
            html,
            html=True
        )

    print("Monthly report email sent successfully.")


@celery_app.task(name="student_application_csv")
def export_student_applications_csv(user_id):

    student = Student.query.filter_by(user_id=user_id).first()
    time.sleep(10)  # Simulate a delay for demonstration purposes
    if not student:
        return {"status": "FAILED"}

    applications = (
        db.session.query(Application)
        .join(PlacementDrive)
        .join(Company)
        .filter(Application.student_id == student.id)
        .order_by(Application.applied_at.desc())
        .all()
    )

    os.makedirs("exports", exist_ok=True)

    filename = f"exports/student_{student.id}.csv"

    with open(filename, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Student ID",
            "Company Name",
            "Drive Title",
            "Application Status",
            "Applied Date"
        ])

        for app in applications:

            writer.writerow([
                student.id,
                app.drive.company.name,
                app.drive.job_title,
                app.status,
                app.applied_at.strftime("%d-%m-%Y")
            ])

    return {
        "status": "SUCCESS",
        "filename": filename
    }  
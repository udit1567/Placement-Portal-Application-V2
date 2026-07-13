from celery_worker import celery_app
from sqlalchemy import func
from mail import send_email
from datetime import datetime,timedelta
import time
from controllers.database import db
from controllers.models import *
from datetime import datetime
import os
import csv



# automated backend job to daily remainder to the eligible students
@celery_app.task(name="send_remainder_email")
def send_remainder_email():

    drives = PlacementDrive.query.all()
    print(f"Found {len(drives)} drives")

    reminder_count = 0

    for drive in drives:

        company = Company.query.get(drive.company_id)

        eligible_branches = []

        for branch in drive.eligible_branches.split(","):
            eligible_branches.append(branch.strip().lower())

        students = Student.query.filter(
            Student.cgpa >= drive.min_cgpa,
            Student.status == "Active").all()

        for student in students:

            print(f"Checking {student.full_name} ({student.branch}, {student.cgpa})")

            if student.branch.lower() not in eligible_branches:
                continue

            already_applied = Application.query.filter_by(
                student_id=student.id,
                drive_id=drive.id,).first()

            if already_applied:
                continue

            print(f"Sending to {student.user.email}")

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
                    html=True,)

                reminder_count += 1
                print("Email sent")

            except Exception as e:
                print(f"Email failed: {e}")

    return f"Sent {reminder_count} reminder emails."




# automated backend job to send monthly repot to the admin via mail
@celery_app.task(name="send_monthly_report_email")
def send_monthly_report_email():

    today = datetime.now()

    start_of_month = datetime(today.year, today.month, 1)

    if today.month == 12:
        next_month = datetime(today.year + 1, 1, 1)
    else:
        next_month = datetime(today.year, today.month + 1, 1)

    # Monthly Statistics
    total_students = Student.query.count()

    total_companies = Company.query.count()

    drives_conducted = PlacementDrive.query.filter(
        PlacementDrive.created_at >= start_of_month,
        PlacementDrive.created_at < next_month).count()

    total_applications = Application.query.filter(
        Application.applied_at >= start_of_month,
        Application.applied_at < next_month).count()

    total_placements = db.session.query(
    func.count(func.distinct(Placement.student_id))).filter(
        Placement.created_at >= start_of_month,
        Placement.created_at < next_month).scalar()

    average_package = db.session.query(
        func.avg(Placement.salary)).filter(
        Placement.created_at >= start_of_month,
        Placement.created_at < next_month).scalar()

    average_package = round(average_package, 2) if average_package else 0

    highest_package = db.session.query(
        func.max(Placement.salary)).filter(
        Placement.created_at >= start_of_month,
        Placement.created_at < next_month).scalar()

    highest_package = round(highest_package, 2) if highest_package else 0

    placement_rate = (round((total_placements / total_students) * 100, 2)if total_students > 0 else 0)

    # HTML Report
    html = f"""
    <html>
    <body style="font-family: Arial, sans-serif;">

        <h2>Monthly Placement Report</h2>

        <p><strong>Report Month:</strong> {today.strftime("%B %Y")}</p>

        <table border="1" cellpadding="8" cellspacing="0" style="border-collapse: collapse;">
            <tr style="background-color:#f2f2f2;">
                <th align="left">Metric</th>
                <th align="left">Value</th>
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
                <td>Applications Received</td>
                <td>{total_applications}</td>
            </tr>

            <tr>
                <td>Total Placements</td>
                <td>{total_placements}</td>
            </tr>

            <tr>
                <td>Average Package</td>
                <td>{average_package:.2f} LPA</td>
            </tr>

            <tr>
                <td>Highest Package</td>
                <td>{highest_package:.2f} LPA</td>
            </tr>

            <tr>
                <td>Placement Rate</td>
                <td>{placement_rate}%</td>
            </tr>

        </table>

        <br>

        <p>
            This is an automatically generated monthly report from the
            <strong>Placement Portal</strong>.
        </p>

    </body>
    </html>
    """

    admin = (User.query.join(User.roles).filter(Role.name == "admin").first())

    if not admin:
        return "No admin user found."

    send_email(
        "no-reply@placementportal.com",
        admin.email,
        f"Monthly Placement Report - {today.strftime('%B %Y')}",
        html,
        html=True
    )

    return "Monthly report email sent successfully."



# user triggered job (Student trigger it from dashbaord to get the csv export of application history)
@celery_app.task(name="student_application_csv")
def export_student_applications_csv(user_id):

    student = Student.query.filter_by(user_id=user_id).first()
    time.sleep(5)      # Demo delay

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
            "Job Title",
            "Location",
            "Package",
            "Application Status",
            "Applied Date"
        ])

        for app in applications:

            writer.writerow([
                student.id,
                app.drive.company.name,
                app.drive.job_title,
                app.drive.location,
                app.drive.package,
                app.status,
                app.applied_at.strftime("%d %b %Y, %I:%M %p")
            ])


    # Sending email with CSV
    user = User.query.get(user_id)

    if user:

        body = f"""
                Hello {student.full_name},

                Your placement application export has been completed successfully.

                The CSV file containing your application history is attached to this email.

                Regards,
                Placement Portal
                """

        send_email(
            from_email="placementportal@gmail.com",
            to_email=user.email,
            subject="Placement Application CSV Export",
            body=body,
            attachment_path=filename)

    return {
        "status": "SUCCESS",
        "filename": filename
    }
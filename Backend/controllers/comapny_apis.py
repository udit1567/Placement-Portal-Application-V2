from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import utils, auth_token_required, roles_required, current_user
from controllers.database import db
from controllers.models import *
from werkzeug.utils import secure_filename
from flask import send_file
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Apis for company profile get and update.
class CompanyProfileApi(Resource):

    @auth_token_required
    @roles_required("company")
    def get(self):

        company = Company.query.filter_by(user_id=current_user.id).first()

        if not company:
            return make_response(jsonify({
                "error": "Company profile not found"
            }), 404)

        return make_response(jsonify({
            "company": {
                "name": company.name,
                "email": current_user.email,
                "industry": company.industry,
                "phone": company.phone,
                "website": company.website,
                "description": company.description,
            }
        }), 200)

    @auth_token_required
    @roles_required("company")
    def put(self):

        data = request.get_json()

        company = Company.query.filter_by(user_id=current_user.id).first()

        if not company:
            return make_response(jsonify({
                "error": "Company profile not found"
            }), 404)

        email = data.get("email")

        if email and email != current_user.email:

            existing = User.query.filter_by(email=email).first()

            if existing:
                return make_response(jsonify({
                    "error": "Email already exists"
                }), 400)

        current_user.email = email
        company.name = data.get("name", company.name)
        company.website = data.get("website", company.website)
        company.description = data.get("description", company.description)
        company.phone = data.get("phone", company.phone)
        company.industry = data.get("industry", company.industry)
        db.session.commit()

        return make_response(jsonify({
            "message": "Company profile updated successfully"
        }), 200)
    
# Apis for company placement drive posting
class PlacementDriveApi(Resource):
    @auth_token_required
    @roles_required("company")
    def post(self):
        data = request.get_json()

        company = Company.query.filter_by(user_id=current_user.id).first()

        if not company:
            return make_response(jsonify({
                "error": "Company profile not found"
            }), 404)

        required_fields = [
            "job_title",
            "job_description",
            "eligible_branches",
            "min_cgpa",
            "package",
            "location",
            "deadline"
        ]

        for field in required_fields:
            if field not in data or data[field] in [None, ""]:
                return make_response(jsonify({
                    "error": f"{field} is required"
                }), 400)

        try:
            deadline = datetime.fromisoformat(data.get("deadline"))
        except ValueError:
            return make_response(jsonify({
                "error": "Invalid deadline format. Use YYYY-MM-DDTHH:MM:SS"
            }), 400)

        drive = PlacementDrive(
            company_id=company.id,
            job_title=data.get("job_title"),
            job_description=data.get("job_description"),
            eligible_branches=",".join(data.get("eligible_branches"))
                if isinstance(data.get("eligible_branches"), list)
                else data.get("eligible_branches"),
            min_cgpa=float(data.get("min_cgpa")),
            package=float(data.get("package")),
            location=data.get("location"),
            deadline=deadline,
        )

        db.session.add(drive)
        db.session.commit()

        return make_response(jsonify({
            "message": "Placement drive created successfully",}), 201)
    
# get the list of all placement drives created earlier
class PlacementDriveListApi(Resource):

    @auth_token_required
    @roles_required("company")
    def get(self):

        company = Company.query.filter_by(user_id=current_user.id).first()

        if not company:
            return make_response(jsonify({
                "error": "Company profile not found"
            }), 404)

        drives = PlacementDrive.query.filter_by(company_id=company.id).order_by(PlacementDrive.created_at.desc()).all()

        return make_response(jsonify({
            "drives": [
                {
                    "id": drive.id,
                    "job_title": drive.job_title,
                    "job_description": drive.job_description,
                    "eligible_branches": drive.eligible_branches.split(","),
                    "min_cgpa": drive.min_cgpa,
                    "package": drive.package,
                    "location": drive.location,
                    "deadline": drive.deadline.isoformat(),
                    "status": drive.status,
                    "created_at": drive.created_at.isoformat(),
                    "applications": len(drive.applications)
                }
                for drive in drives
            ]
        }), 200)
    
# api to edit an existing placement drive details
class PlacementDriveUpdateApi(Resource):

    @auth_token_required
    @roles_required("company")
    def put(self, drive_id):

        company = Company.query.filter_by(user_id=current_user.id).first()
        if not company:
            return {"error": "Company profile not found"}, 404

        drive = PlacementDrive.query.filter_by(
            id=drive_id,
            company_id=company.id
        ).first()

        if not drive:
            return {"error": "Placement drive not found"}, 404

        data = request.get_json()

        drive.job_title = data.get("job", drive.job_title)
        drive.job_description = data.get("description", drive.job_description)
        drive.location = data.get("location", drive.location)
        drive.package = float(data.get("package", drive.package))
        drive.min_cgpa = float(data.get("min_cgpa", drive.min_cgpa))

        if "eligible_branches" in data:
            drive.eligible_branches = data["eligible_branches"]
        db.session.commit()

        return {
            "message": "Placement drive updated successfully"
        }, 200
    
# api to get the apllicant for your company
class CompanyApplicantsApi(Resource):
    @auth_token_required
    @roles_required("company")
    def get(self):

        company = Company.query.filter_by(user_id=current_user.id).first()

        if not company:
            return {"error": "Company not found"}, 404

        applications = (
            db.session.query(Application)
            .join(Student, Student.id == Application.student_id)
            .join(PlacementDrive, PlacementDrive.id == Application.drive_id)
            .filter(PlacementDrive.company_id == company.id)
            .order_by(Application.applied_at.desc())
            .all()
        )

        applicants = []

        for app in applications:
            applicants.append({
                "id": app.id,
                "studentName": app.student.full_name,
                "branch": app.student.branch,
                "cgpa": app.student.cgpa,
                "driveTitle": app.drive.job_title,
                "appliedDate": app.applied_at.strftime("%d %b %Y"),
                "status": app.status,
                "resumeUrl": os.path.basename(app.student.resume_url)
            })

        return {
            "applicants": applicants
        }, 200

# api to update the placement drive status   
class PlacementDriveStatusApi(Resource):

    @auth_token_required
    @roles_required("company")
    def put(self, drive_id):

        company = Company.query.filter_by(user_id=current_user.id).first()
        if not company:
            return {"error": "Company profile not found"}, 404

        drive = PlacementDrive.query.filter_by(
            id=drive_id,
            company_id=company.id
        ).first()

        if not drive:
            return {"error": "Placement drive not found"}, 404

        data = request.get_json()

        status = data.get("status")

        allowed_status = [
            "Upcoming",
            "Active",
            "Closed",
            "Completed"
        ]

        if status not in allowed_status:
            return {"error": "Invalid drive status"}, 400

        drive.status = status

        db.session.commit()

        return {
            "message": "Drive status updated successfully"
        }, 200


# api to update application status for an applicant
class ApplicationStatusApi(Resource):

    @auth_token_required
    @roles_required("company")
    def put(self, application_id):

        company = Company.query.filter_by(user_id=current_user.id).first()
        if not company:
            return {"error": "Company profile not found"}, 404

        application = (
            Application.query
            .join(PlacementDrive)
            .filter(
                Application.id == application_id,
                PlacementDrive.company_id == company.id
            )
            .first()
        )

        if not application:
            return {"error": "Application not found"}, 404

        data = request.get_json()

        status = data.get("status")

        allowed_status = [
            "Applied",
            "Shortlisted",
            "Interview Scheduled",
            "Selected",
            "Rejected"
        ]

        if status not in allowed_status:
            return {"error": "Invalid application status"}, 400

        application.status = status

        if status == "Selected":

            placement = Placement.query.filter_by(
                student_id=application.student_id,
                drive_id=application.drive_id
            ).first()

            if not placement:
                placement = Placement(
                    student_id=application.student_id,
                    company_id=application.drive.company_id,
                    drive_id=application.drive_id,
                    position=application.drive.job_title,
                    salary=application.drive.package
                )
                db.session.add(placement)

        db.session.commit()

        return {
            "message": "Application status updated successfully"
        }, 200
    

# api to schedule interview for an applicant
class ScheduleInterviewApi(Resource):

    @auth_token_required
    @roles_required("company")
    def post(self, application_id):

        company = Company.query.filter_by(user_id=current_user.id).first()
        if not company:
            return {"error": "Company profile not found"}, 404

        application = (
            Application.query
            .join(PlacementDrive, PlacementDrive.id == Application.drive_id)
            .filter(
                Application.id == application_id,
                PlacementDrive.company_id == company.id
            )
            .first()
        )

        if not application:
            return {
                "error": "Application not found or does not belong to your company"
            }, 404

        data = request.get_json()

        interview_date = data.get("interview_date")
        interview_type = data.get("interview_type")

        if not interview_date or not interview_type:
            return {
                "error": "Interview date and interview type are required"
            }, 400

        try:
            interview_datetime = datetime.strptime(
                interview_date,
                "%Y-%m-%d %H:%M:%S"
            )
        except ValueError:
            return {
                "error": "Invalid datetime format"
            }, 400

        existing = Interview.query.filter_by(
            application_id=application.id
        ).first()

        if existing:
            return {"error": "Interview already scheduled"}, 400

        interview = Interview(
            application_id=application.id,
            interview_date=interview_datetime,
            interview_type=interview_type,
        )

        db.session.add(interview)
        application.status = "Interview Scheduled"

        db.session.commit()

        student = Student.query.get(application.student_id)

        subject = f"Interview Scheduled - {application.drive.job_title}"

        body = f"""
                    Dear {student.full_name},

                    Congratulations!

                    Your interview has been scheduled by {company.name}.

                    Interview Details
                    -----------------------------
                    Company : {company.name}
                    Job Role: {application.drive.job_title}
                    Date    : {interview.interview_date.strftime('%d %B %Y')}
                    Time    : {interview.interview_date.strftime('%I:%M %p')}
                    Type    : {interview.interview_type}

                    Please be available on time.

                    Best of Luck!

                    Regards,
                    {current_user.email}
                    """

        try:
            from mail import send_email
            send_email(
                from_email=current_user.email,
                to_email=student.user.email,
                subject=subject,
                body=body
            )
            print(f"Email sending successful")
        except Exception as e:
            print(f"Email sending failed: {e}")

        return {
            "message": "Interview scheduled successfully"
        }, 201

# api to get the student resume    
class ResumeApi(Resource):
    def get(self, filename):
        file_path = os.path.join(
            BASE_DIR,
            "uploads",
            "resumes",
            filename
        )

        if not os.path.exists(file_path):
            return {
                "error": "Resume not found"
            }, 404

        return send_file(
            file_path,
            mimetype="application/pdf",
            as_attachment=False
        )
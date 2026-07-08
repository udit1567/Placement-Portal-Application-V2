from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import utils, auth_token_required, roles_required, current_user
from controllers.database import db
from controllers.models import *
from werkzeug.utils import secure_filename
from controllers.cache import cache
import os


class StudentProfileApi(Resource):

    @auth_token_required
    @roles_required("student")
    def get(self):

        student = Student.query.filter_by(user_id=current_user.id).first()

        if not student:
            return make_response(jsonify({
                "error": "Student profile not found"
            }), 404)

        return make_response(jsonify({
            "student": {
                "name": student.full_name,
                "email": current_user.email,
                "phone": student.phone,
                "branch": student.branch,
                "cgpa": student.cgpa,
                "graduationYear": student.graduation_year,
                "resumeName": student.resume_url
            }
        }), 200)

    @auth_token_required
    @roles_required("student")
    def put(self):

        data = request.form
        resume = request.files.get("resume")
        student = Student.query.filter_by(user_id=current_user.id).first()

        if not student:
            return make_response(jsonify({
                "error": "Student profile not found"
            }), 404)

        email = data.get("email")
        if email and email != current_user.email:

            existing_user = User.query.filter_by(email=email).first()

            if existing_user:
                return make_response(jsonify({
                    "error": "Email already exists"
                }), 400)

            current_user.email = email

        student.full_name = data.get("name", student.full_name)
        student.phone = data.get("phone", student.phone)
        student.branch = data.get("branch", student.branch)

        if data.get("cgpa"):
            student.cgpa = float(data.get("cgpa"))

        if data.get("graduationYear"):
            student.graduation_year = int(data.get("graduationYear"))

        if resume:

            upload_folder = "uploads/resumes"
            os.makedirs(upload_folder, exist_ok=True)

            filename = secure_filename(resume.filename)

            filepath = os.path.join(upload_folder, filename)

            resume.save(filepath)

            student.resume_url = filepath

        db.session.commit()

        return make_response(jsonify({
            "message": "Profile updated successfully",
            "student": {
                "name": student.full_name,
                "email": current_user.email,
                "phone": student.phone,
                "branch": student.branch,
                "cgpa": student.cgpa,
                "graduationYear": student.graduation_year,
                "resumeName": student.resume_url
            }
        }), 200)
    

class ActivePlacementDrivesApi(Resource):

    @auth_token_required
    @roles_required("student")
    def get(self):

        drives = PlacementDrive.query.filter_by(status="Active").all()

        return make_response(jsonify({
            "drives": [
                {
                    "id": drive.id,
                    "company": drive.company.name,
                    "job_title": drive.job_title,
                    "job_description": drive.job_description,
                    "eligible_branches": drive.eligible_branches.split(","),
                    "min_cgpa": drive.min_cgpa,
                    "package": drive.package,
                    "location": drive.location,
                    "deadline": drive.deadline.isoformat(),
                    "status": drive.status,
                    "created_at": drive.created_at.isoformat()
                }
                for drive in drives
            ]
        }), 200)
    

class ApplyPlacementDriveApi(Resource):

    @auth_token_required
    @roles_required("student")
    def post(self, drive_id):

        # Get logged-in student
        student = Student.query.filter_by(user_id=current_user.id).first()

        if not student:
            return make_response(jsonify({
                "message": "Student not found."
            }), 404)

        # Check if drive exists
        drive = PlacementDrive.query.get(drive_id)

        if not drive:
            return make_response(jsonify({
                "message": "Placement drive not found."
            }), 404)

        # Only active drives can be applied to
        if drive.status != "Active":
            return make_response(jsonify({
                "message": "This placement drive is not accepting applications."
            }), 400)

        # Deadline check
        if drive.deadline < datetime.utcnow():
            return make_response(jsonify({
                "message": "Application deadline has passed."
            }), 400)

        # Branch eligibility
        eligible_branches = [
            branch.strip()
            for branch in drive.eligible_branches.split(",")
        ]

        if student.branch not in eligible_branches:
            return make_response(jsonify({
                "message": "You are not eligible for this drive."
            }), 400)

        # CGPA eligibility
        if student.cgpa < drive.min_cgpa:
            return make_response(jsonify({
                "message": f"Minimum CGPA required is {drive.min_cgpa}."
            }), 400)

        # Already applied?
        existing = Application.query.filter_by(
            student_id=student.id,
            drive_id=drive.id
        ).first()

        if existing:
            return make_response(jsonify({
                "message": "You have already applied for this drive."
            }), 409)

        application = Application(
            student_id=student.id,
            drive_id=drive.id,
            status="Applied"
        )

        db.session.add(application)
        db.session.commit()

        return make_response(jsonify({
            "message": "Application submitted successfully.",
            "application": {
                "id": application.id,
                "drive_id": drive.id,
                "status": application.status,
                "applied_at": application.applied_at.isoformat()
            }
        }), 201)
    

class StudentApplicationsApi(Resource):
    @auth_token_required
    @roles_required("student")
    def get(self):

        student = Student.query.filter_by(
            user_id=current_user.id
        ).first()

        if not student:
            return {
                "error": "Student not found"
            }, 404

        applications = (
            db.session.query(Application)
            .join(PlacementDrive)
            .join(Company)
            .filter(Application.student_id == student.id)
            .order_by(Application.applied_at.desc())
            .all()
        )

        return {
            "applications": [
                {
                    "id": app.id,
                    "company": app.drive.company.name,
                    "jobTitle": app.drive.job_title,
                    "location": app.drive.location,
                    "package": app.drive.package,
                    "appliedDate": app.applied_at.strftime("%d %b %Y"),
                    "status": app.status
                }
                for app in applications
            ]
        }, 200
    

class StudentApplicationReport(Resource):
    @auth_token_required
    @roles_required("student")
    def get(self):
        from task import export_student_applications_csv
        task = export_student_applications_csv.delay(current_user.id)
        return {
            "message": "Export started",
            "task_id": task.id
        }, 202

from celery_config import celery_app
class ExportStatusApi(Resource):

    @auth_token_required
    @roles_required("student")
    def get(self, task_id):

        task = celery_app.AsyncResult(task_id)

        if task.state == "PENDING":

            return {
                "state": "PENDING"
            }

        elif task.state == "SUCCESS":

            return {
                "state": "SUCCESS",
            }

        elif task.state == "FAILURE":

            return {
                "state": "FAILURE"
            }

        return {
            "state": task.state
        }
    

from flask import send_file
class DownloadStudentCSV(Resource):

    @auth_token_required
    @roles_required("student")
    def get(self):

        student = Student.query.filter_by(
            user_id=current_user.id
        ).first()

        filename = f"exports/student_{student.id}.csv"

        return send_file(
            filename,
            mimetype="text/csv",
            as_attachment=True,
            download_name="applications.csv"
        )
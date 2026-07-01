from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import utils, auth_token_required, roles_required, current_user
from controllers.database import db
from controllers.models import *
from werkzeug.utils import secure_filename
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

        # Read multipart/form-data
        data = request.form
        resume = request.files.get("resume")

        student = Student.query.filter_by(user_id=current_user.id).first()

        if not student:
            return make_response(jsonify({
                "error": "Student profile not found"
            }), 404)

        # Update email only if sent
        email = data.get("email")
        if email and email != current_user.email:

            existing_user = User.query.filter_by(email=email).first()

            if existing_user:
                return make_response(jsonify({
                    "error": "Email already exists"
                }), 400)

            current_user.email = email

        # Update student details
        student.full_name = data.get("name", student.full_name)
        student.phone = data.get("phone", student.phone)
        student.branch = data.get("branch", student.branch)

        if data.get("cgpa"):
            student.cgpa = float(data.get("cgpa"))

        if data.get("graduationYear"):
            student.graduation_year = int(data.get("graduationYear"))

        # Save uploaded resume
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
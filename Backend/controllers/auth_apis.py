from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import utils, auth_token_required, roles_required
from controllers.user_datastore import user_datastore
from controllers.database import db
from flask import request
from .models import User, Student, Company
from flask_restful import Resource
from werkzeug.utils import secure_filename
import os

class LoginApi(Resource):
    def post(self):
        data = request.get_json()

        if not data:
            return make_response(
                jsonify({"error": "Invalid input"}),400)

        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return make_response(jsonify({"error": "Email and password are required"}),400)

        user = user_datastore.find_user(email=email)

        if user is None or not utils.verify_password(password, user.password):
            return make_response(jsonify({"error": "Invalid email or password"}),401)
        
        role_names = [role.name for role in user.roles]

        if "student" in role_names:
            student = Student.query.filter_by(user_id=user.id).first()

            if student and student.status == "Blocked":
                return make_response(
                    jsonify({
                        "error": "Your account has been blocked. Please contact the administrator."
                    }),403)
            
        elif "company" in role_names:
            company = Company.query.filter_by(user_id=user.id).first()

            if company:
                if company.status == "Pending":
                    return make_response(
                        jsonify({"error": "Your company registration is pending admin approval."}),403)

                elif company.status == "Rejected":
                    return make_response(
                        jsonify({
                            "error": "Your company registration has been rejected. Please contact the administrator."}),403)

                elif company.status == "Blocked":
                    return make_response(
                        jsonify({
                            "error": "Your company account has been blocked. Please contact the administrator."}),403)

        utils.login_user(user)
        auth_token = user.get_auth_token()

        return make_response(
            jsonify({
                "message": "Login successful",
                "user": {
                    "email": user.email,
                    "role": [role.name for role in user.roles],
                    "auth_token": auth_token,
                },
            }),
            200,
        )
        

class LogoutApi(Resource):
    @auth_token_required
    def post(self):
        utils.logout_user()
        return make_response(jsonify({'message': 'Logout successful'}), 200)
    

# api to register a new student
class StudentRegisterApi(Resource):
    def post(self):
        form = request.form

        email = form.get("email")
        password = form.get("password")

        if not email or not password:
            return {"error": "Email and password are required"}, 400

        if user_datastore.find_user(email=email):
            return {"error": "Email already exists"}, 400

        role = user_datastore.find_role("student")

        user = user_datastore.create_user(
            email=email,
            password=utils.hash_password(password),
            roles=[role],
        )

        db.session.flush()

        resume = request.files.get("resume")
        resume_path = self._save_resume(resume) if resume else None

        student = Student(
            user_id=user.id,
            full_name=form.get("full_name"),
            branch=form.get("branch"),
            cgpa=float(form.get("cgpa")),
            graduation_year=int(form.get("graduation_year")),
            phone=form.get("phone"),
            resume_url=resume_path,
        )

        db.session.add(student)
        db.session.commit()

        return {
            "message": "Student registered successfully",
            "resume_uploaded": resume is not None,
        }, 201

    @staticmethod
    def _save_resume(resume):
        filename = secure_filename(resume.filename)

        upload_folder = os.path.join("uploads", "resumes")
        os.makedirs(upload_folder, exist_ok=True)

        file_path = os.path.join(upload_folder, filename)
        resume.save(file_path)

        return file_path
    
#api to register a new company
class CompanyRegisterApi(Resource):
    def post(self):
        data = request.get_json()

        if not data:
            return {"error": "Invalid input"}, 400

        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return {"error": "Email and password are required"}, 400

        if user_datastore.find_user(email=email):
            return {"error": "Email already exists"}, 400

        role = user_datastore.find_role("company")

        user = user_datastore.create_user(
            email=email,
            password=utils.hash_password(password),
            roles=[role],
        )

        db.session.flush()

        company = Company(
            user_id=user.id,
            name=data.get("companyName"),
            website=data.get("website"),
            phone=data.get("phone"),
            industry=data.get("industry"),
            description=data.get("description"),
        )

        db.session.add(company)
        db.session.commit()

        return {"message": "Company registered successfully"}, 201
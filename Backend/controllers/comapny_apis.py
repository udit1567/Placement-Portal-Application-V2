from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import utils, auth_token_required, roles_required, current_user
from controllers.database import db
from controllers.models import *
from werkzeug.utils import secure_filename
import os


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
                "website": company.website,
                "description": company.description,
                "approved": company.approved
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

        db.session.commit()

        return make_response(jsonify({
            "message": "Company profile updated successfully",
            "company": {
                "name": company.name,
                "email": current_user.email,
                "website": company.website,
                "description": company.description,
            }
        }), 200)
    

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
            status="open"
        )

        db.session.add(drive)
        db.session.commit()

        return make_response(jsonify({
            "message": "Placement drive created successfully",
            "drive": {
                "id": drive.id,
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
        }), 201)
    

class PlacementDriveListApi(Resource):

    @auth_token_required
    @roles_required("company")
    def get(self):

        company = Company.query.filter_by(user_id=current_user.id).first()

        if not company:
            return make_response(jsonify({
                "error": "Company profile not found"
            }), 404)

        drives = PlacementDrive.query.filter_by(
            company_id=company.id
        ).order_by(PlacementDrive.created_at.desc()).all()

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
    

class PlacementDriveDetailApi(Resource):

    @auth_token_required
    @roles_required("company")
    def put(self, drive_id):

        data = request.get_json()

        company = Company.query.filter_by(user_id=current_user.id).first()

        if not company:
            return make_response(jsonify({
                "error": "Company profile not found"
            }), 404)

        drive = PlacementDrive.query.filter_by(
            id=drive_id,
            company_id=company.id
        ).first()

        if not drive:
            return make_response(jsonify({
                "error": "Placement drive not found"
            }), 404)

        if "job_title" in data:
            drive.job_title = data["job_title"]

        if "job_description" in data:
            drive.job_description = data["job_description"]

        if "eligible_branches" in data:
            drive.eligible_branches = (
                ",".join(data["eligible_branches"])
                if isinstance(data["eligible_branches"], list)
                else data["eligible_branches"]
            )

        if "min_cgpa" in data:
            drive.min_cgpa = float(data["min_cgpa"])

        if "package" in data:
            drive.package = float(data["package"])

        if "location" in data:
            drive.location = data["location"]

        if "deadline" in data:
            try:
                drive.deadline = datetime.fromisoformat(data["deadline"])
            except ValueError:
                return make_response(jsonify({
                    "error": "Invalid deadline format. Use YYYY-MM-DDTHH:MM:SS"
                }), 400)

        db.session.commit()

        return make_response(jsonify({
            "message": "Placement drive updated successfully",
            "drive": {
                "id": drive.id,
                "job_title": drive.job_title,
                "job_description": drive.job_description,
                "eligible_branches": drive.eligible_branches.split(","),
                "min_cgpa": drive.min_cgpa,
                "package": drive.package,
                "location": drive.location,
                "deadline": drive.deadline.isoformat(),
                "status": drive.status
            }
        }), 200)
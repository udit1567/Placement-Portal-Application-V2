from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import utils, auth_token_required, roles_required
from controllers.database import db
from controllers.models import *
from controllers.cache import cache
from sqlalchemy import func
import os


# Api to get pending placement drives for Approval by Admin
class PendingPlacementDrivesApi(Resource):

    @auth_token_required
    @roles_required("admin")
    
    def get(self):

        drives = PlacementDrive.query.filter_by(
            status="Upcoming"
        ).order_by(PlacementDrive.created_at.desc()).all()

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

# Api to get pending companies for Approval by Admin
class PendingCompaniesApi(Resource):
    @auth_token_required  
    @roles_required('admin')
    def get(self):
        companies = Company.query.filter_by(status='Pending').all()

        return make_response(jsonify({
            "companies": [
                {
                    "id": company.id,
                    "name": company.name,
                    "industry": company.industry,
                    "website": company.website,
                    "status": company.status,
                    "description": company.description,
                    "phone": company.phone,
                    "created_at": company.created_at.isoformat()
                }
                for company in companies
            ]
        }), 200)

    

# Api to get all companies for Admin
class AdminGetCompaniesApi(Resource):
    @auth_token_required
    @roles_required("admin")
    def get(self):

        companies = Company.query.all()

        return make_response(jsonify({
            "companies": [
                {
                    "id": company.id,
                    "name": company.name,
                    "email": company.user.email,
                    "website": company.website,
                    "phone": company.phone,
                    "industry": company.industry,
                    "description": company.description,
                    "status": company.status,
                    "created_at": company.created_at.isoformat()
                }
                for company in companies
            ]
        }), 200)
    
# Api to get all students for Admin   
class AdminGetStudentsApi(Resource):
    @auth_token_required
    @roles_required("admin")
    def get(self):

        students = Student.query.all()

        return make_response(jsonify({
            "students": [
                {
                    "id": student.id,
                    "name": student.full_name,
                    "email": student.user.email,
                    "branch": student.branch,
                    "cgpa": student.cgpa,
                    "status": student.status,
                    "phone": student.phone,
                    "graduation_year": student.graduation_year,
                    "resumeUrl": os.path.basename(student.resume_url),
                    "created_at": student.created_at.isoformat()
                }
                for student in students
            ]
        }), 200)
    
# Api to update company status {"Pending", "Approved", "Rejected", "Blocked"} by Admin
class AdminCompanyStatusApi(Resource):
    @auth_token_required
    @roles_required("admin")
    def put(self, company_id):

        company = Company.query.get(company_id)

        if not company:
            return {"message": "Company not found"}, 404

        data = request.get_json()
        status = data.get("status")
        allowed = {"Pending", "Approved", "Rejected", "Blocked"}

        if status not in allowed:
            return {"message": "Invalid status"}, 400

        company.status = status
        db.session.commit()

        return {
            "message": f"Company status updated to {status}"
        }, 200
    
# Api to update student status {"Active", "Blocked"} by Admin
class AdminStudentStatusApi(Resource):
    @auth_token_required
    @roles_required("admin")
    def put(self, student_id):

        student = Student.query.get(student_id)

        if not student:
            return {"message": "Student not found"}, 404

        data = request.get_json()

        status = data.get("status")

        allowed = {"Active", "Blocked"}

        if status not in allowed:
            return {"message": "Invalid status"}, 400

        student.status = status
        db.session.commit()

        return {
            "message": f"Student status updated to {status}"
        }, 200

# API to update placement drive status
class AdminPlacementDriveStatusApi(Resource):

    @auth_token_required
    @roles_required("admin")
    def put(self, drive_id):

        drive = PlacementDrive.query.get(drive_id)

        if not drive:
            return make_response(jsonify({
                "message": "Placement drive not found"
            }), 404)

        data = request.get_json()
        status = data.get("status")

        allowed_statuses = ["Active", "Rejected", "Completed"]

        if status not in allowed_statuses:
            return make_response(jsonify({
                "message": "Invalid status"
            }), 400)

        # Optional transition validation
        if drive.status == "Upcoming" and status not in ["Active", "Rejected"]:
            return make_response(jsonify({
                "message": "Upcoming drives can only be activated or rejected"
            }), 400)

        if drive.status == "Active" and status != "Completed":
            return make_response(jsonify({
                "message": "Active drives can only be completed"
            }), 400)

        drive.status = status
        db.session.commit()

        return make_response(jsonify({
            "message": f"Placement drive {status.lower()} successfully",
            "drive": {
                "id": drive.id,
                "status": drive.status
            }
        }), 200)
    

# Api to get all placement drives for Admin
class AdminPlacementDrives(Resource):

    @auth_token_required
    @roles_required("admin")
    def get(self):

        drives = PlacementDrive.query.order_by(
            PlacementDrive.created_at.desc()
        ).all()

        return {
            "drives": [
                {
                    "id": drive.id,
                    "company": {
                        "id": drive.company.id,
                        "name": drive.company.name
                    } if drive.company else None,
                    "job_title": drive.job_title,
                    "job_description": drive.job_description,
                    "eligible_branches": drive.eligible_branches,
                    "min_cgpa": drive.min_cgpa,
                    "package": drive.package,
                    "location": drive.location,
                    "deadline": drive.deadline.isoformat(),
                    "status": drive.status,
                    "created_at": drive.created_at.isoformat()
                }
                for drive in drives
            ]
        }, 200
       
# Api to get all placement drive applications for Admin
class AdminApplications(Resource):

    @auth_token_required
    @roles_required("admin")
    @cache.cached(timeout=30)
    def get(self):

        applications = (
            Application.query
            .order_by(Application.applied_at.desc())
            .all()
        )

        return {
            "applications": [
                {
                    "id": application.id,
                    "studentName": application.student.full_name,
                    "branch": application.student.branch,
                    "driveName": application.drive.job_title,
                    "company": application.drive.company.name,
                    "appliedDate": application.applied_at.strftime("%d-%m-%Y %H:%M"),
                    "status": application.status
                }
                for application in applications
            ]
        }, 200
    

# Api to get reports for Admin
class AdminReportsApi(Resource):
    @auth_token_required
    @roles_required("admin")
    def get(self):

        total_students = Student.query.count()
        total_companies = Company.query.filter_by(status="Approved").count()
        total_drives = PlacementDrive.query.count()

        # Unique placed students
        total_placements = Placement.query.with_entities(Placement.student_id).distinct().count()

        placement_rate = (
            round((total_placements / total_students) * 100, 2)
            if total_students else 0
        )

        department_stats = []

        branches = Student.query.with_entities(Student.branch).distinct().all()

        for (branch,) in branches:

            total = Student.query.filter_by(branch=branch).count()

            placed = (
                db.session.query(
                    func.count(func.distinct(Placement.student_id))
                )
                .join(Student, Placement.student_id == Student.id)
                .filter(Student.branch == branch)
                .scalar()
            )

            department_stats.append({
                "branch": branch,
                "students": total,
                "placed": placed,
                "placement_rate": round((placed / total) * 100, 2) if total else 0
            })

        return make_response(jsonify({
            "overall": {
                "students": total_students,
                "companies": total_companies,
                "drives": total_drives,
                "placements": total_placements,
                "placement_rate": placement_rate
            },
            "departments": department_stats
        }), 200)

# Api to get statistics for Admin
class AdminStatsApi(Resource):
    @auth_token_required
    @roles_required("admin")
    @cache.cached(timeout=30)
    def get(self):

        students_count = Student.query.count()

        companies_count = Company.query.filter_by(
            status="Approved"
        ).count()

        active_drives_count = PlacementDrive.query.filter_by(
            status="Active"
        ).count()

        placed_students_count = Placement.query.with_entities(Placement.student_id).distinct().count()

        return make_response(jsonify({
            "studentsCount": students_count,
            "companiesCount": companies_count,
            "activeDrivesCount": active_drives_count,
            "placedStudentsCount": placed_students_count
        }), 200)
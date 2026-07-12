from flask import Flask
from flask_security import Security
from flask_restful import Api

from controllers.database import db
from controllers.config import Config
from controllers.user_datastore import user_datastore
from flask_cors import CORS
from controllers.cache import cache
cors = CORS()
def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    cache.init_app(app)
    cors.init_app(app,origins=["*"], supports_credentials=True)
    security = Security(app, user_datastore)

    api = Api(app, prefix='/api')
    with app.app_context():
        db.create_all()

        admin_role = user_datastore.find_or_create_role(name='admin', description='Administrator')
        student_role = user_datastore.find_or_create_role(name='student', description='Student')
        company_role = user_datastore.find_or_create_role(name='company', description='Company')

        if not user_datastore.find_user(email='admin@gmail.com'):
            user_datastore.create_user(
                email='admin@gmail.com',
                password='admin123',
                roles=[admin_role]
            )
        db.session.commit()

    return app, api

app, api = create_app()




from controllers.auth_apis import LoginApi, LogoutApi, StudentRegisterApi, CompanyRegisterApi

api.add_resource(LoginApi, '/login')
api.add_resource(LogoutApi, '/logout')
api.add_resource(StudentRegisterApi, '/students/register')
api.add_resource(CompanyRegisterApi, '/companies/register')

from controllers.admin_apis import (PendingPlacementDrivesApi,
                                    PendingCompaniesApi, 
                                    GetCompaniesApi, 
                                    GetStudentsApi,
                                    CompanyStatusApi,
                                    StudentStatusApi,
                                    AdminPlacementDriveStatusApi,
                                    AdminPlacementDrives,
                                    AdminApplications,
                                    AdminReportsApi,
                                    AdminStatsApi)
api.add_resource(PendingPlacementDrivesApi, '/admin/drives/pending')
api.add_resource(PendingCompaniesApi, '/admin/companies/pending')
api.add_resource(GetCompaniesApi, '/admin/companies')
api.add_resource(GetStudentsApi, '/admin/students')
api.add_resource(CompanyStatusApi, '/admin/companies/status/<int:company_id>')
api.add_resource(StudentStatusApi, '/admin/students/status/<int:student_id>')
api.add_resource(AdminPlacementDriveStatusApi, '/admin/drives/status/<int:drive_id>')
api.add_resource(AdminPlacementDrives, '/admin/drives')
api.add_resource(AdminApplications, '/admin/applications')
api.add_resource(AdminReportsApi, '/admin/reports')
api.add_resource(AdminStatsApi, '/admin/stats')

from controllers.student_apis import (StudentProfileApi, 
                                      ActivePlacementDrivesApi, 
                                      ApplyPlacementDriveApi,
                                      StudentApplicationsApi,
                                      StudentCompaniesApi,
                                      StudentApplicationReport,
                                      ExportStatusApi,
                                      DownloadStudentCSV) 
api.add_resource(StudentProfileApi, '/student/profile')
api.add_resource(StudentCompaniesApi,'/student/companies')
api.add_resource(ActivePlacementDrivesApi, '/student/drives')
api.add_resource(ApplyPlacementDriveApi, '/student/apply/<int:drive_id>')
api.add_resource(StudentApplicationsApi, '/student/applications')
api.add_resource(StudentApplicationReport, '/student/export/applications')
api.add_resource(ExportStatusApi, '/student/applications/reports/status/<string:task_id>')
api.add_resource(DownloadStudentCSV, '/student/applications/reports/download')


from controllers.comapny_apis import (CompanyProfileApi,
                                      PlacementDriveApi, 
                                      PlacementDriveUpdateApi, 
                                      PlacementDriveListApi, 
                                      CompanyApplicantsApi,
                                      PlacementDriveStatusApi,
                                      ApplicationStatusApi,
                                      ScheduleInterviewApi,
                                      ResumeApi)
api.add_resource(CompanyProfileApi, '/company/profile')
api.add_resource(PlacementDriveApi, '/company/drives')
api.add_resource(PlacementDriveListApi, '/company/drives')
api.add_resource(PlacementDriveUpdateApi, '/company/drives/<int:drive_id>')
api.add_resource(CompanyApplicantsApi, '/company/applicants')
api.add_resource(PlacementDriveStatusApi, '/company/drives/status/<int:drive_id>')
api.add_resource(ApplicationStatusApi, '/company/applications/status/<int:application_id>')
api.add_resource(ScheduleInterviewApi, '/company/interviews/<int:application_id>')
api.add_resource(ResumeApi, "/company/resumes/<string:filename>")

if __name__ == '__main__':
    app.run(debug=True)
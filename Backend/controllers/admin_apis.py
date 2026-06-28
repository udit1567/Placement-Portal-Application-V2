from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import utils, auth_token_required, roles_required
from controllers.database import db
from controllers.models import *


 

class GetCompanyListApi(Resource):
    @auth_token_required
    @roles_required('admin')
    def get(self):
        companies = Company.query.filter_by(approved = True).all()
        company_list = []
        for company in companies:
            company_data = {
                'id': company.id,
                'name': company.name,
                'description': company.description,
                'website': company.website
            }
            company_list.append(company_data)
        
        return make_response(jsonify({'companies': company_list}), 200)
    
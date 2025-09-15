from flask import Blueprint, request, jsonify, session
from src.models.project import Project, db

project_bp = Blueprint('project', __name__)

def require_auth():
    if 'user_id' not in session:
        return jsonify({'error': 'Authentification requise'}), 401
    return None

@project_bp.route('/projects', methods=['GET'])
def get_projects():
    auth_error = require_auth()
    if auth_error:
        return auth_error
    
    projects = Project.query.all()
    return jsonify([project.to_dict() for project in projects]), 200

@project_bp.route('/projects', methods=['POST'])
def create_project():
    auth_error = require_auth()
    if auth_error:
        return auth_error
    
    data = request.get_json()
    
    if not data or 'nom_projet' not in data:
        return jsonify({'error': 'Nom du projet requis'}), 400
    
    project = Project(nom_projet=data['nom_projet'])
    db.session.add(project)
    db.session.commit()
    
    return jsonify({
        'message': 'Projet créé avec succès',
        'project': project.to_dict()
    }), 201


from flask import Blueprint, request, jsonify, session
from src.models.donation import Donation, db
from src.models.project import Project
from datetime import datetime, date
from sqlalchemy import func

donation_bp = Blueprint('donation', __name__)

def require_auth():
    if 'user_id' not in session:
        return jsonify({'error': 'Authentification requise'}), 401
    return None

@donation_bp.route('/donations', methods=['POST'])
def create_donation():
    auth_error = require_auth()
    if auth_error:
        return auth_error
    
    data = request.get_json()
    
    required_fields = ['montant', 'nom_donneur', 'projet_id']
    for field in required_fields:
        if not data or field not in data:
            return jsonify({'error': f'{field} requis'}), 400
    
    # Vérifier que le projet existe
    project = Project.query.get(data['projet_id'])
    if not project:
        return jsonify({'error': 'Projet non trouvé'}), 404
    
    donation = Donation(
        montant=float(data['montant']),
        nom_donneur=data['nom_donneur'],
        projet_id=data['projet_id']
    )
    
    db.session.add(donation)
    db.session.commit()
    
    return jsonify({
        'message': 'Donation enregistrée avec succès',
        'donation': donation.to_dict()
    }), 201

@donation_bp.route('/donations/daily-summary', methods=['GET'])
def get_daily_summary():
    auth_error = require_auth()
    if auth_error:
        return auth_error
    
    # Obtenir la date d'aujourd'hui
    today = date.today()
    
    # Total des donations du jour
    total_today = db.session.query(func.sum(Donation.montant)).filter(
        func.date(Donation.date_donation) == today
    ).scalar() or 0
    
    # Total par projet pour aujourd'hui
    project_totals = db.session.query(
        Project.nom_projet,
        func.sum(Donation.montant).label('total')
    ).join(Donation).filter(
        func.date(Donation.date_donation) == today
    ).group_by(Project.id, Project.nom_projet).all()
    
    # Donations du jour
    donations_today = Donation.query.filter(
        func.date(Donation.date_donation) == today
    ).all()
    
    return jsonify({
        'date': today.isoformat(),
        'total_journee': float(total_today),
        'totaux_par_projet': [
            {'projet': nom, 'total': float(total)} 
            for nom, total in project_totals
        ],
        'donations': [donation.to_dict() for donation in donations_today]
    }), 200

@donation_bp.route('/donations/history', methods=['GET'])
def get_donation_history():
    auth_error = require_auth()
    if auth_error:
        return auth_error
    
    # Paramètres de recherche optionnels
    date_param = request.args.get('date')
    projet_id = request.args.get('projet_id')
    
    query = Donation.query
    
    if date_param:
        try:
            search_date = datetime.strptime(date_param, '%Y-%m-%d').date()
            query = query.filter(func.date(Donation.date_donation) == search_date)
        except ValueError:
            return jsonify({'error': 'Format de date invalide. Utilisez YYYY-MM-DD'}), 400
    
    if projet_id:
        query = query.filter(Donation.projet_id == projet_id)
    
    donations = query.order_by(Donation.date_donation.desc()).all()
    
    return jsonify([donation.to_dict() for donation in donations]), 200

@donation_bp.route('/donations/summary-by-date', methods=['GET'])
def get_summary_by_date():
    auth_error = require_auth()
    if auth_error:
        return auth_error
    
    # Résumé des donations groupées par date
    daily_summaries = db.session.query(
        func.strftime('%Y-%m-%d', Donation.date_donation).label('date'),
        func.sum(Donation.montant).label('total'),
        func.count(Donation.id).label('nombre_donations')
    ).group_by(func.date(Donation.date_donation)).order_by(
        func.date(Donation.date_donation).desc()
    ).all()
    
    return jsonify([
        {
            'date': summary.date,
            'total': float(summary.total),
            'nombre_donations': summary.nombre_donations
        }
        for summary in daily_summaries
    ]), 200


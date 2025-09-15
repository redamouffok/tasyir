from src.models.user import db
from datetime import datetime

class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    montant = db.Column(db.Float, nullable=False)
    nom_donneur = db.Column(db.String(200), nullable=False)
    projet_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    date_donation = db.Column(db.DateTime, default=datetime.utcnow)

    # Relation avec le projet
    projet = db.relationship('Project', backref=db.backref('donations', lazy=True))

    def __repr__(self):
        return f'<Donation {self.montant} par {self.nom_donneur}>'

    def to_dict(self):
        return {
            'id': self.id,
            'montant': self.montant,
            'nom_donneur': self.nom_donneur,
            'projet_id': self.projet_id,
            'projet_nom': self.projet.nom_projet if self.projet else None,
            'date_donation': self.date_donation.isoformat() if self.date_donation else None
        }


from src.models.user import db

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom_projet = db.Column(db.String(200), nullable=False)

    def __repr__(self):
        return f'<Project {self.nom_projet}>'

    def to_dict(self):
        return {
            'id': self.id,
            'nom_projet': self.nom_projet
        }


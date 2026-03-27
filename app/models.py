from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    clients       = db.relationship('Client', backref='owner', lazy=True, cascade='all, delete-orphan')
    expenses      = db.relationship('Expense', backref='owner', lazy=True, cascade='all, delete-orphan')

    def set_password(self, pw):    self.password_hash = generate_password_hash(pw)
    def check_password(self, pw):  return check_password_hash(self.password_hash, pw)

class Client(db.Model):
    __tablename__ = 'clients'
    id       = db.Column(db.Integer, primary_key=True)
    user_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    client_id= db.Column(db.String(20), nullable=False)   # e.g. "C-001"
    name     = db.Column(db.String(100), nullable=False)
    phone    = db.Column(db.String(20))
    area     = db.Column(db.String(60))
    pkg      = db.Column(db.String(30))
    amt      = db.Column(db.Integer, default=0)
    payments = db.relationship('Payment', backref='client', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return dict(id=self.id, client_id=self.client_id, name=self.name,
                    phone=self.phone, area=self.area, pkg=self.pkg, amt=self.amt)

class Payment(db.Model):
    __tablename__ = 'payments'
    id         = db.Column(db.Integer, primary_key=True)
    client_id  = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    month_key  = db.Column(db.String(7), nullable=False)  # "2025-06"
    status     = db.Column(db.String(10), default='unpaid')
    paid_date  = db.Column(db.String(10))

    def to_dict(self):
        return dict(client_id=self.client_id, month_key=self.month_key,
                    status=self.status, paid_date=self.paid_date)

class Expense(db.Model):
    __tablename__ = 'expenses'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    month_key  = db.Column(db.String(7), nullable=False)
    name       = db.Column(db.String(120), nullable=False)
    amt        = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return dict(id=self.id, month_key=self.month_key, name=self.name, amt=self.amt)
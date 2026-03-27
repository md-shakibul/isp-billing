from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Client, Payment, Expense

main_bp = Blueprint('main', __name__)

# ── Clients ────────────────────────────────────────────
@main_bp.route('/api/clients', methods=['GET'])
@login_required
def get_clients():
    clients = Client.query.filter_by(user_id=current_user.id).all()
    return jsonify([c.to_dict() for c in clients])

@main_bp.route('/api/clients', methods=['POST'])
@login_required
def add_client():
    d = request.get_json()
    if not d.get('name'):
        return jsonify({'error': 'Name required'}), 400
    # Auto-generate client_id if not provided
    if not d.get('client_id'):
        count = Client.query.filter_by(user_id=current_user.id).count()
        d['client_id'] = f"C-{str(count+1).zfill(3)}"
    # Check duplicate client_id for this user
    if Client.query.filter_by(user_id=current_user.id, client_id=d['client_id']).first():
        return jsonify({'error': 'Client ID already exists'}), 409
    c = Client(user_id=current_user.id, client_id=d['client_id'], name=d['name'],
               phone=d.get('phone',''), area=d.get('area',''),
               pkg=d.get('pkg','10 Mbps'), amt=int(d.get('amt',0)))
    db.session.add(c)
    db.session.commit()
    return jsonify(c.to_dict()), 201

@main_bp.route('/api/clients/<int:cid>', methods=['DELETE'])
@login_required
def delete_client(cid):
    c = Client.query.filter_by(id=cid, user_id=current_user.id).first_or_404()
    db.session.delete(c)
    db.session.commit()
    return jsonify({'ok': True})

# ── Payments ───────────────────────────────────────────
@main_bp.route('/api/payments/<month_key>', methods=['GET'])
@login_required
def get_payments(month_key):
    # Only return payments for clients belonging to this user
    client_ids = [c.id for c in Client.query.filter_by(user_id=current_user.id).all()]
    payments = Payment.query.filter(Payment.client_id.in_(client_ids), Payment.month_key==month_key).all()
    return jsonify([p.to_dict() for p in payments])

@main_bp.route('/api/payments', methods=['POST'])
@login_required
def set_payment():
    d = request.get_json()
    c = Client.query.filter_by(id=d['client_id'], user_id=current_user.id).first_or_404()
    p = Payment.query.filter_by(client_id=c.id, month_key=d['month_key']).first()
    if d['status'] == 'unpaid':
        if p:
            db.session.delete(p)
    else:
        if not p:
            p = Payment(client_id=c.id, month_key=d['month_key'])
            db.session.add(p)
        p.status = 'paid'
        p.paid_date = d.get('paid_date', '')
    db.session.commit()
    return jsonify({'ok': True})

# ── Expenses ───────────────────────────────────────────
@main_bp.route('/api/expenses/<month_key>', methods=['GET'])
@login_required
def get_expenses(month_key):
    exps = Expense.query.filter_by(user_id=current_user.id, month_key=month_key).all()
    return jsonify([e.to_dict() for e in exps])

@main_bp.route('/api/expenses', methods=['POST'])
@login_required
def add_expense():
    d = request.get_json()
    if not d.get('name') or not d.get('amt'):
        return jsonify({'error': 'Name and amount required'}), 400
    e = Expense(user_id=current_user.id, month_key=d['month_key'],
                name=d['name'], amt=int(d['amt']))
    db.session.add(e)
    db.session.commit()
    return jsonify(e.to_dict()), 201

@main_bp.route('/api/expenses/<int:eid>', methods=['DELETE'])
@login_required
def delete_expense(eid):
    e = Expense.query.filter_by(id=eid, user_id=current_user.id).first_or_404()
    db.session.delete(e)
    db.session.commit()
    return jsonify({'ok': True})
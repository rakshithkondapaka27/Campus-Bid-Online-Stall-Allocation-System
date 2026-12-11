from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.models import Stall, Bid
from app import db
from datetime import datetime

admin = Blueprint('admin', __name__)

@admin.before_request
@login_required
def admin_required():
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('main.index'))

@admin.route('/dashboard')
def dashboard():
    stalls = Stall.query.all()
    for stall in stalls:
        stall.highest_bid = Bid.query.filter_by(stall_id=stall.id).order_by(Bid.amount.desc()).first()
    return render_template('admin_dashboard.html', stalls=stalls)

@admin.route('/stall/<int:stall_id>/finalize', methods=['POST'])
def finalize_bid(stall_id):
    stall = Stall.query.get_or_404(stall_id)
    if stall.status == 'allocated':
        flash('Already allocated', 'warning')
        return redirect(url_for('admin.dashboard'))
    
    highest_bid = Bid.query.filter_by(stall_id=stall_id).order_by(Bid.amount.desc()).first()
    if not highest_bid:
        flash('No bids found', 'warning')
        return redirect(url_for('admin.dashboard'))
    
    try:
        stall.status = 'allocated'
        for bid in stall.bids:
            bid.status = 'accepted' if bid.id == highest_bid.id else 'rejected'
        db.session.commit()
        flash(f'Stall allocated to {highest_bid.bidder.username}', 'success')
    except Exception:
        db.session.rollback()
        flash('Error occurred', 'danger')
    return redirect(url_for('admin.dashboard'))

@admin.route('/add_stall', methods=['POST'])
def add_stall():
    try:
        new_stall = Stall(
            name=request.form['name'],
            location=request.form['location'],
            description=request.form['description'],
            base_price=float(request.form['base_price']),
            event_date=datetime.strptime(request.form['event_date'], '%Y-%m-%d'),
            status='available'
        )
        db.session.add(new_stall)
        db.session.commit()
        flash('New stall added!', 'success')
    except Exception:
        db.session.rollback()
        flash('Error adding stall', 'danger')
    return redirect(url_for('admin.dashboard'))

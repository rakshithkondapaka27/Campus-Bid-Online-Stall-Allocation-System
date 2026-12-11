from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.models import Stall, Bid
from app import db

vendor = Blueprint('vendor', __name__)

@vendor.before_request
@login_required
def vendor_required():
    if current_user.role != 'vendor' and not current_user.is_admin:
        flash('Access denied. Vendor privileges required.', 'danger')
        return redirect(url_for('main.index'))

@vendor.route('/dashboard')
def dashboard():
    stalls = Stall.query.filter_by(vendor_id=current_user.id).all()
    for stall in stalls:
        stall.highest_bid = Bid.query.filter_by(stall_id=stall.id).order_by(Bid.amount.desc()).first()
    return render_template('vendor_dashboard.html', stalls=stalls)

@vendor.route('/stall/<int:stall_id>/finalize', methods=['POST'])
def finalize_bid(stall_id):
    stall = Stall.query.get_or_404(stall_id)
    
    # Security check: only owner or admin can finalize
    if stall.vendor_id != current_user.id and not current_user.is_admin:
        flash('You do not have permission to manage this stall.', 'danger')
        return redirect(url_for('vendor.dashboard'))

    if stall.status == 'allocated':
        flash('Stall already allocated.', 'warning')
        return redirect(url_for('vendor.dashboard'))
    
    highest_bid = Bid.query.filter_by(stall_id=stall_id).order_by(Bid.amount.desc()).first()
    if not highest_bid:
        flash('No bids found to accept.', 'warning')
        return redirect(url_for('vendor.dashboard'))
    
    try:
        stall.status = 'allocated'
        for bid in stall.bids:
            bid.status = 'accepted' if bid.id == highest_bid.id else 'rejected'
        db.session.commit()
        flash(f'Bid accepted! Stall allocated to {highest_bid.bidder.username}', 'success')
    except Exception:
        db.session.rollback()
        flash('An error occurred while finalizing.', 'danger')
    
    return redirect(url_for('vendor.dashboard'))

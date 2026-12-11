from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app.models import Stall, Bid
from app import db

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/stalls')
def stalls():
    try:
        stalls = Stall.query.all()
        for stall in stalls:
            highest_bid = Bid.query.filter_by(stall_id=stall.id).order_by(Bid.amount.desc()).first()
            stall.highest_bid = highest_bid.amount if highest_bid else stall.base_price
            stall.total_bids = Bid.query.filter_by(stall_id=stall.id).count()
        return render_template('stalls.html', stalls=stalls)
    except Exception as e:
        flash('Error loading stalls. Please try again.', 'danger')
        return redirect(url_for('main.index'))

@main.route('/place_bid/<int:stall_id>', methods=['POST'])
@login_required
def place_bid(stall_id):
    try:
        amount = float(request.form.get('amount', 0))
        stall = Stall.query.get_or_404(stall_id)
        
        if stall.status == 'allocated':
            return jsonify({'success': False, 'message': 'This stall has already been allocated'}), 400
        
        if amount < stall.base_price:
            return jsonify({'success': False, 'message': f'Bid amount must be at least ₹{stall.base_price:,.2f}'}), 400
            
        highest_bid = Bid.query.filter_by(stall_id=stall_id).order_by(Bid.amount.desc()).first()
        if highest_bid and amount <= highest_bid.amount:
            return jsonify({'success': False, 'message': f'Your bid must be higher than the current highest bid (₹{highest_bid.amount:,.2f})'}), 400
        
        bid = Bid(user_id=current_user.id, stall_id=stall_id, amount=amount, status='pending')
        if stall.status == 'available':
            stall.status = 'ongoing'
        
        db.session.add(bid)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Bid placed successfully!'})
    except (ValueError, Exception) as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'An error occurred. Please try again.'}), 500

@main.route('/my_bids')
@login_required
def my_bids():
    user_bids = Bid.query.filter_by(user_id=current_user.id).order_by(Bid.timestamp.desc()).all()
    # Update bid status logic removed from route to keep it clean (moved to property or helper usually)
    return render_template('my_bids.html', bids=user_bids)

@main.route('/stall/<int:stall_id>/recent_bids')
@login_required
def get_stall_bids(stall_id):
    recent_bids = Bid.query.filter_by(stall_id=stall_id).order_by(Bid.timestamp.desc()).limit(5).all()
    bids_data = [{
        'amount': bid.amount,
        'timestamp': bid.timestamp.isoformat(),
        'is_user_bid': bid.user_id == current_user.id
    } for bid in recent_bids]
    return jsonify({'bids': bids_data})

from app import create_app, db
from app.models import User, Stall, Bid
from werkzeug.security import generate_password_hash
from datetime import datetime

app = create_app()
with app.app_context():
    db.drop_all() # Clear existing data for schema change
    db.create_all()
    
    # Add Admin
    admin = User(username='admin', email='admin@campusbid.com', role='admin')
    admin.set_password('admin123')
    db.session.add(admin)
    
    # Add Vendor
    vendor = User(username='vendor1', email='vendor@example.com', role='vendor')
    vendor.set_password('vendor123')
    db.session.add(vendor)
    
    # Add Student (to place bids)
    student = User(username='student1', email='student@example.com', role='student')
    student.set_password('student123')
    db.session.add(student)
    
    db.session.flush() # Get IDs
    
    # Add Sample Stalls
    stalls = [
        Stall(name='Food Court Stall A', location='Main Entrance', description='Prime food location', 
              base_price=2000.0, event_date=datetime(2025, 4, 15), vendor_id=vendor.id),
        Stall(name='Tech Expo Booth 1', location='Engineering Block', description='Large demo space', 
              base_price=3500.0, event_date=datetime(2025, 4, 15), vendor_id=vendor.id),
        Stall(name='Art Gallery Space', location='Creative Arts Center', description='Well-lit area for art', 
              base_price=2500.0, event_date=datetime(2025, 4, 15), vendor_id=admin.id)
    ]
    for stall in stalls:
        db.session.add(stall)
    
    db.session.commit()
    print(f"Database initialized and seeded! Stalls: {Stall.query.count()}, Vendor: {vendor.username}")

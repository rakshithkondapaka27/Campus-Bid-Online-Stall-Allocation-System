from app import create_app, db
from app.models import User, Stall, Bid
from werkzeug.security import generate_password_hash
from datetime import datetime

app = create_app()

@app.cli.command("init-db")
def init_db():
    """Initialize the database with sample data."""
    db.create_all()
    
    # Add Admin
    if not User.query.filter_by(role='admin').first():
        admin = User(username='admin', email='admin@campusbid.com', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)
    
    # Add Sample Stalls
    if Stall.query.first() is None:
        stalls = [
            Stall(name='Food Court Stall A', location='Main Entrance', description='Prime food location', 
                  base_price=2000.0, event_date=datetime(2025, 4, 15)),
            Stall(name='Tech Expo Booth 1', location='Engineering Block', description='Large demo space', 
                  base_price=3500.0, event_date=datetime(2025, 4, 15))
        ]
        for stall in stalls:
            db.session.add(stall)
    
    db.session.commit()
    print("Database initialized!")

if __name__ == '__main__':
    app.run()

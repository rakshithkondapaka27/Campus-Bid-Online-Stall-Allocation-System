from app import create_app, db
from app.models import User, Stall, Bid

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Stall': Stall, 'Bid': Bid}

if __name__ == '__main__':
    app.run(debug=True)

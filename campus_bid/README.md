# Campus Bid: Online Stall Allocation System

A web-based platform for real-time stall bidding and allocation in college events. This system provides a transparent and automated way to manage stall bookings, making the process more efficient and fair for all participants.

## Features

- User registration and authentication (Students, Vendors, Admins)
- Real-time stall bidding system
- Automated stall allocation
- Live bid updates and notifications
- Secure payment integration
- User-friendly interface
- Mobile-responsive design

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd campus_bid
```

2. Create a virtual environment and activate it:
```bash
python -m venv venv
.\venv\Scripts\activate
```

3. Install the required packages:
```bash
pip install -r requirements.txt
```

4. Initialize the database:
```bash
flask db init
flask db migrate
flask db upgrade
```

5. Run the application:
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Project Structure

```
campus_bid/
├── app.py              # Main application file
├── requirements.txt    # Project dependencies
├── static/            # Static files
│   ├── css/          # CSS stylesheets
│   └── js/           # JavaScript files
└── templates/         # HTML templates
    ├── base.html     # Base template
    ├── index.html    # Home page
    ├── login.html    # Login page
    ├── register.html # Registration page
    └── stalls.html   # Stalls listing page
```

## Usage

1. Register as a student or vendor
2. Browse available stalls
3. Place bids on desired stalls
4. Monitor your bid status in real-time
5. Receive notifications for bid updates

## Contributing

1. Fork the repository
2. Create a new branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

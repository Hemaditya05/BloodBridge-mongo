# BloodBridge

BloodBridge is a Flask-based blood donation matching web app built to connect donors and requesters through a simple MongoDB-backed workflow. Users can register, log in, submit blood requests, view matching requests by blood type, and respond to donation opportunities from the dashboard.

## Features

- User registration and login with session-based authentication
- Blood request submission with location and urgency details
- Dashboard view that shows matching pending requests for the logged-in user's blood type
- Request detail page for reviewing requester and request information
- Donation confirmation flow that marks a request as donated
- MongoDB Atlas storage for users and blood requests
- Responsive front-end templates with custom styling

## Tech Stack

- Python 3
- Flask
- MongoDB Atlas
- PyMongo
- python-dotenv
- HTML, CSS, and JavaScript

## Project Structure

```text
Bloodbank/
	app.py
	dynamo_app.py
	requirements.txt
	templates/
	static/
```

## Prerequisites

- Python 3.10 or newer
- A MongoDB Atlas cluster or other MongoDB instance
- Git

## Setup

1. Clone the repository and open the `Bloodbank` folder.
2. Create and activate a virtual environment.
3. Install the dependencies.
4. Configure your MongoDB connection string.
5. Start the Flask application.

### Windows

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the `Bloodbank` directory and add your MongoDB connection string:

```env
MONGO_URI=mongodb+srv://<username>:<password>@<cluster-url>/
```

The application expects `MONGO_URI` to be set before startup.

## Run the App

```bash
python app.py
```

The server runs on `http://localhost:5000` by default.

## Main Routes

- `/` - Landing page
- `/register` - Create a new user account
- `/login` - Sign in
- `/confirm` - Registration confirmation screen
- `/dashboard` - View matching donation requests
- `/request` - Submit a new blood request
- `/respond/<request_id>` - Review and respond to a request
- `/donate-blood/<request_id>` - Mark a request as donated

## Data Model

The app uses two MongoDB collections:

- `users` - Stores user profile, email, password, and blood type
- `requests` - Stores blood request details, requester email, location, urgency, status, and date

## Screenshots

The interface includes a landing page, registration flow, dashboard, request form, and request response view. Add screenshots here if you want a visual walkthrough of the app.

## Notes

- The current project is configured for development use with Flask debug mode enabled.
- If you change templates or static assets, restart the app to see the updates.

## License

No license has been specified for this project yet.

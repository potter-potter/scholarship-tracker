# Scholarship Tracker MVP

A lightweight web app that helps parents and students track college scholarships and never miss deadlines.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables

```bash
cp .env.example .env
# Edit .env if needed (defaults work for local development)
```

### 3. Run the Server

```bash
python -m uvicorn app:app --reload
```

The app will be available at: **http://localhost:8000**

## Features

- ✅ **Email Authentication** - Simple email-based login (no password required for MVP)
- ✅ **Scholarship Tracking** - Add and track multiple scholarships
- ✅ **Deadline Tracking** - See days remaining at a glance
- ✅ **Status Updates** - Track progress (Not Started → Submitted → Won/Lost)
- ✅ **Email Reminders** - Automated reminders at 30, 14, 7, and 1 days before deadline
- ✅ **Dashboard** - Centralized view with stats and quick access

## Database

SQLite database is created automatically on first run at `scholarship_tracker.db`

## Email Reminders

The app includes a background scheduler (APScheduler) that runs daily at 9 AM to check for upcoming deadlines and send email reminders.

### Development Mode

In development mode (when `SENDGRID_API_KEY` is not set), reminders are logged to console instead of sent.

### Production Mode

To send actual emails:
1. Get a SendGrid API key: https://sendgrid.com
2. Add to `.env`:
   ```
   SENDGRID_API_KEY=your_key_here
   ```

## Project Structure

```
workspace/
├── app.py              # FastAPI application with all routes
├── models.py           # SQLAlchemy models (User, Scholarship, ReminderLog)
├── database.py         # Database configuration
├── auth.py             # Authentication logic
├── email_service.py    # Email sending and reminder checking
├── scheduler.py        # Background job scheduler
├── requirements.txt    # Python dependencies
├── .env                # Environment variables (local dev)
├── .env.example        # Template for environment variables
└── static/             # CSS and static files
```

## API Endpoints

### Public Routes
- `GET /` - Home (redirects to dashboard or login)
- `GET /login` - Login page
- `POST /auth/login` - Login endpoint
- `GET /logout` - Logout endpoint

### Protected Routes
- `GET /dashboard` - Main dashboard with all scholarships
- `GET /scholarships/new` - Create new scholarship form
- `POST /scholarships` - Create scholarship
- `GET /scholarships/{id}` - View scholarship details
- `GET /scholarships/{id}/edit` - Edit scholarship form
- `POST /scholarships/{id}` - Update scholarship
- `GET /scholarships/{id}/delete` - Delete scholarship

### Admin/Debug Routes
- `GET /api/reminders/check` - Manually trigger reminder check

## Core Entities

### User
```
- id (auto-increment)
- email (unique)
- created_at
```

### Scholarship
```
- id (auto-increment)
- user_id (foreign key)
- name
- amount (optional)
- deadline_date
- status (NOT_STARTED, IN_PROGRESS, ESSAY_DRAFT, SUBMITTED, WON, LOST)
- notes (optional)
- created_at
```

### ReminderLog
```
- id (auto-increment)
- scholarship_id (foreign key)
- user_id (foreign key)
- reminder_type (30d, 14d, 7d, 1d)
- sent_at
```

## Reminder Logic

For each scholarship:
- Reminders are sent 30, 14, 7, and 1 days before deadline
- Each reminder is logged to prevent duplicates
- In dev mode, reminders are logged to console
- In production mode, emails are sent via SendGrid

## Development Notes

- Database is in `.gitignore` by default (local only)
- Session cookies expire after 7 days
- No password required for MVP (email only)
- HTTPS recommended for production

## Next Steps

- Deploy to Render or Fly.io
- Add mobile app
- Add scholarship scraping
- Add AI essay assistant

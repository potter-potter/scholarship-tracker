# Scholarship Tracker SaaS (MVP)

## Overview

A lightweight web app that helps parents and students track college scholarships and never miss deadlines.

The system is intentionally simple:
- Users manually enter scholarships
- The system tracks deadlines
- The system sends automated email reminders before deadlines
- Users can mark application status

This is NOT a college admissions platform.
This is NOT a CRM.
This is a deadline prevention tool.

---

## Core Value Proposition

Users avoid losing scholarship money due to missed deadlines.

The product provides:
- Centralized scholarship tracking
- Deadline visibility
- Automated email reminders
- Simple status tracking

---

## Tech Stack

### Backend
- Python 3.11+
- FastAPI
- Jinja2 templates
- SQLAlchemy (or raw sqlite3 if preferred)

### Database
- SQLite (MVP)
- Migratable to Postgres later

### Background Jobs
- APScheduler (simple MVP choice)

### Email Provider
- SendGrid OR Resend

### Frontend
- Server-rendered HTML (Jinja2)
- Minimal CSS (no frameworks required)

### Deployment
- Render or Fly.io

---

## Core Entities

### User
- id (uuid or int)
- email
- created_at

### Scholarship
- id
- user_id
- name
- amount (optional int)
- deadline_date (date)
- status (string enum)
- notes (text optional)
- created_at

### ReminderLog
- id
- scholarship_id
- user_id
- reminder_type (30d, 14d, 7d, 1d)
- sent_at

---

## Status Enum

- NOT_STARTED
- IN_PROGRESS
- ESSAY_DRAFT
- SUBMITTED
- WON
- LOST

---

## Core Features (MVP Scope)

### 1. Authentication (Simple)
- Email-based login (password optional for MVP)
- Session cookie authentication

---

### 2. Dashboard
Route: `/dashboard`

Shows:
- List of scholarships
- Days until deadline
- Status
- Total potential value summary

---

### 3. Create Scholarship
Route: `/scholarships/new`

Fields:
- name
- amount
- deadline_date
- notes

---

### 4. Edit Scholarship
Route: `/scholarships/{id}`

Update:
- status
- notes
- deadline

---

### 5. Email Reminders

Daily scheduled job:

Trigger reminders when:
- 30 days before deadline
- 14 days before deadline
- 7 days before deadline
- 1 day before deadline

Each reminder is logged to prevent duplicates.

---

### 6. Email Content

Subject:
- "Scholarship deadline in X days: {name}"

Body:
- Scholarship name
- Amount
- Deadline date
- Status
- Link to dashboard

---

## Business Logic

### Reminder Rule

For each scholarship:
days_left = deadline_date - today



If days_left in [30, 14, 7, 1]:
- check ReminderLog
- if not sent → send email

---

## Non-Goals (IMPORTANT)

- No mobile app (yet)
- No AI generation
- No scraping scholarships
- No integrations with schools
- No complex permissions
- No team features

---

## Deployment Architecture
Browser
↓
FastAPI (Jinja2)
↓
SQLite DB
↓
Background Scheduler
↓
Email Service (SendGrid/Resend)


---

## MVP Success Criteria

You succeed if:

- 10 users sign up
- 3 users actively add scholarships
- 1 user receives a reminder email and says "this saved me"

---

## Future Features (DO NOT BUILD YET)

- Mobile app
- Scholarship scraping
- AI essay assistant
- Recommendation engine
- School integration



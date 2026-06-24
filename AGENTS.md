# agents.md — Scholarship Tracker SaaS

This file guides AI coding agents (Copilot, ChatGPT, etc.) on how to contribute to this project.

---

## Primary Objective

Build a minimal, production-ready MVP that:

- Tracks scholarships
- Stores deadlines
- Sends reminder emails
- Requires minimal maintenance
- Uses FastAPI + SQLite + Jinja2

Do NOT introduce complexity beyond MVP scope.

---

## Architecture Principles

### 1. Simplicity over abstraction
- Prefer direct SQL or simple ORM models
- Avoid repository patterns unless necessary

### 2. No frontend frameworks
- Use Jinja2 templates only
- No React, Vue, or Angular

### 3. Vertical slice first
Always implement full feature flow:
UI → API → DB → background job → email

---

## Coding Guidelines

### Backend
- FastAPI routes should be minimal and explicit
- Keep business logic in `/services` module
- Keep DB access in `/models` or `/db`

### Database
- SQLite only in MVP
- Use migrations only if absolutely necessary

---

## Email System Rules

- All emails must go through a single module:
  `/services/email_service.py`
- No inline email logic in routes
- All reminders must be idempotent (no duplicates)

---

## Background Jobs

- Use APScheduler
- One job only: `check_scholarship_deadlines`
- Runs once per day

---

## UI Rules

- Use Jinja2 templates in `/templates`
- Keep pages simple:
  - dashboard.html
  - scholarship_form.html
  - login.html
- No JavaScript unless absolutely required

---

## Data Integrity Rules

- Always validate dates on backend
- Never trust client input for deadline logic
- Ensure reminder logs prevent duplicate emails

---

## Feature Priority

### MUST HAVE (MVP)
- Create scholarship
- Edit scholarship
- Dashboard
- Email reminders
- SQLite persistence

### SHOULD NOT HAVE (yet)
- Payments
- Analytics dashboards
- AI features
- Mobile apps
- External integrations

---

## AI Agent Behavior Rules

If uncertain:
- Choose simpler implementation
- Prefer deletion over addition of features
- Ask for confirmation only if blocking core flow

---

## Definition of Done

A feature is complete only when:
- It works end-to-end
- It persists in SQLite
- It is visible in UI
- It has no background TODO dependencies


## Model Usage Rules (IMPORTANT)

Different tasks must use different model “intelligence levels” to control cost and quality:

### 1. Tool calls / API operations / DB queries
- Use: **cheap / fast model**
- Examples:
  - SQL queries
  - CRUD operations
  - sending emails
  - scheduled job execution
- Rule: prioritize speed and cost over reasoning

---

### 2. Code writing / refactoring / debugging
- Use: **medium model**
- Examples:
  - FastAPI route creation
  - Jinja templates
  - business logic functions
  - bug fixes
- Rule: balance correctness and speed

---

### 3. Architecture / system design / product decisions
- Use: **smart / strongest model available**
- Examples:
  - database schema design
  - system architecture changes
  - feature planning
  - scaling decisions
- Rule: prioritize reasoning quality over cost

---

### 4. Safety rule
If unsure which category a task belongs to:
- default to **medium model**
- escalate to **smart model only when design-level reasoning is required**
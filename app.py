from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime, date
from pathlib import Path
import os
import logging

from database import init_db, get_db
from models import User, Scholarship, ReminderLog
from auth import get_current_user, login_user
from email_service import check_and_send_reminders
from scheduler import start_scheduler, stop_scheduler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize database
init_db()

app = FastAPI()


@app.on_event("startup")
async def startup_event():
    """Initialize scheduler on startup"""
    start_scheduler()
    logger.info("Application startup complete")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown scheduler on app shutdown"""
    stop_scheduler()
    logger.info("Application shutdown complete")

# Mount static files
base_dir = Path(__file__).parent
static_dir = base_dir / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Create static dir if it doesn't exist
static_dir.mkdir(exist_ok=True)


@app.get("/", response_class=HTMLResponse)
async def home():
    """Home page redirects to dashboard or login"""
    return """
    <!DOCTYPE html>
    <html>
    <head><title>Scholarship Tracker</title></head>
    <body>
        <script>
            if (document.cookie.includes("user_email")) {
                window.location.href = "/dashboard";
            } else {
                window.location.href = "/login";
            }
        </script>
    </body>
    </html>
    """


@app.get("/login", response_class=HTMLResponse)
async def login_page():
    """Login page"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Login - Scholarship Tracker</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; }
            .container { background: #f5f5f5; padding: 30px; border-radius: 8px; }
            input, button { width: 100%; padding: 10px; margin: 10px 0; font-size: 16px; }
            button { background: #007bff; color: white; border: none; cursor: pointer; border-radius: 4px; }
            button:hover { background: #0056b3; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Scholarship Tracker</h1>
            <p>Never miss a scholarship deadline again.</p>
            <form action="/auth/login" method="post">
                <input type="email" name="email" placeholder="Enter your email" required>
                <button type="submit">Login</button>
            </form>
        </div>
    </body>
    </html>
    """


@app.post("/auth/login")
async def login(request: Request, db: Session = Depends(get_db)):
    """Login endpoint"""
    form_data = await request.form()
    email = form_data.get("email", "").strip()
    
    if not email:
        raise HTTPException(status_code=400, detail="Email required")
    
    user = login_user(email, db)
    
    response = RedirectResponse(url="/dashboard", status_code=303)
    response.set_cookie("user_email", email, max_age=7*24*3600)  # 7 days
    return response


@app.get("/logout")
async def logout():
    """Logout endpoint"""
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("user_email")
    return response


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    """Dashboard showing all scholarships"""
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/login", status_code=303)
    
    scholarships = db.query(Scholarship).filter(Scholarship.user_id == user.id).order_by(Scholarship.deadline_date).all()
    
    today = date.today()
    total_amount = sum(s.amount or 0 for s in scholarships)
    upcoming = sum(1 for s in scholarships if s.deadline_date > today)
    
    scholarship_rows = ""
    for s in scholarships:
        days_left = (s.deadline_date - today).days
        days_color = "red" if days_left <= 7 else "orange" if days_left <= 14 else "green"
        scholarship_rows += f"""
        <tr>
            <td><a href="/scholarships/{s.id}">{s.name}</a></td>
            <td>${s.amount or 'N/A'}</td>
            <td>{s.deadline_date}</td>
            <td style="color: {days_color};"><strong>{days_left}</strong></td>
            <td>{s.status}</td>
            <td><a href="/scholarships/{s.id}/edit">Edit</a> | <a href="/scholarships/{s.id}/delete" onclick="return confirm('Delete?')">Delete</a></td>
        </tr>
        """
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dashboard - Scholarship Tracker</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ font-family: Arial, sans-serif; background: #f9f9f9; }}
            .navbar {{ background: #007bff; color: white; padding: 15px 20px; display: flex; justify-content: space-between; }}
            .navbar a {{ color: white; text-decoration: none; margin-left: 20px; }}
            .container {{ max-width: 1200px; margin: 20px auto; padding: 0 20px; }}
            .stats {{ display: flex; gap: 20px; margin-bottom: 20px; }}
            .stat-box {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); flex: 1; }}
            .stat-box h3 {{ color: #666; font-size: 14px; margin-bottom: 10px; }}
            .stat-box .number {{ font-size: 32px; font-weight: bold; color: #007bff; }}
            table {{ width: 100%; background: white; border-collapse: collapse; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            th, td {{ padding: 15px; text-align: left; border-bottom: 1px solid #eee; }}
            th {{ background: #f5f5f5; font-weight: bold; }}
            a {{ color: #007bff; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
            .btn {{ display: inline-block; background: #28a745; color: white; padding: 10px 20px; border-radius: 4px; text-decoration: none; margin-top: 20px; }}
            .btn:hover {{ background: #218838; }}
        </style>
    </head>
    <body>
        <div class="navbar">
            <h1>Scholarship Tracker</h1>
            <div>
                <span>{user.email}</span>
                <a href="/logout">Logout</a>
            </div>
        </div>
        <div class="container">
            <div class="stats">
                <div class="stat-box">
                    <h3>Total Scholarships</h3>
                    <div class="number">{len(scholarships)}</div>
                </div>
                <div class="stat-box">
                    <h3>Upcoming Deadlines</h3>
                    <div class="number">{upcoming}</div>
                </div>
                <div class="stat-box">
                    <h3>Total Value</h3>
                    <div class="number">${total_amount:,}</div>
                </div>
            </div>
            
            <h2>Scholarships</h2>
            <table>
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Amount</th>
                        <th>Deadline</th>
                        <th>Days Left</th>
                        <th>Status</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {scholarship_rows if scholarship_rows else '<tr><td colspan="6" style="text-align: center;">No scholarships yet. <a href="/scholarships/new">Add one</a></td></tr>'}
                </tbody>
            </table>
            
            <a href="/scholarships/new" class="btn">+ Add Scholarship</a>
        </div>
    </body>
    </html>
    """


@app.get("/scholarships/new", response_class=HTMLResponse)
async def new_scholarship_page(request: Request, db: Session = Depends(get_db)):
    """New scholarship form"""
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/login", status_code=303)
    
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Add Scholarship - Scholarship Tracker</title>
        <style>
            body { font-family: Arial, sans-serif; background: #f9f9f9; }
            .navbar { background: #007bff; color: white; padding: 15px 20px; }
            .container { max-width: 600px; margin: 20px auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            label { display: block; margin-top: 15px; font-weight: bold; }
            input, textarea { width: 100%; padding: 10px; margin-top: 5px; font-size: 14px; border: 1px solid #ddd; border-radius: 4px; }
            textarea { resize: vertical; min-height: 100px; }
            button { background: #007bff; color: white; padding: 10px 20px; border: none; cursor: pointer; border-radius: 4px; margin-top: 20px; font-size: 16px; }
            button:hover { background: #0056b3; }
            .cancel { background: #6c757d; }
            .cancel:hover { background: #5a6268; }
        </style>
    </head>
    <body>
        <div class="navbar">
            <h1>Add Scholarship</h1>
        </div>
        <div class="container">
            <form action="/scholarships" method="post">
                <label>Scholarship Name *</label>
                <input type="text" name="name" required>
                
                <label>Amount (optional)</label>
                <input type="number" name="amount" min="0">
                
                <label>Deadline Date *</label>
                <input type="date" name="deadline_date" required>
                
                <label>Notes (optional)</label>
                <textarea name="notes"></textarea>
                
                <button type="submit">Create Scholarship</button>
                <a href="/dashboard" style="display: inline-block; margin-left: 10px;"><button type="button" class="cancel">Cancel</button></a>
            </form>
        </div>
    </body>
    </html>
    """


@app.post("/scholarships")
async def create_scholarship(request: Request, db: Session = Depends(get_db)):
    """Create a new scholarship"""
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/login", status_code=303)
    
    form_data = await request.form()
    
    scholarship = Scholarship(
        user_id=user.id,
        name=form_data.get("name"),
        amount=int(form_data.get("amount")) if form_data.get("amount") else None,
        deadline_date=datetime.strptime(form_data.get("deadline_date"), "%Y-%m-%d").date(),
        notes=form_data.get("notes"),
        status="NOT_STARTED"
    )
    db.add(scholarship)
    db.commit()
    
    return RedirectResponse(url="/dashboard", status_code=303)


@app.get("/scholarships/{scholarship_id}", response_class=HTMLResponse)
async def view_scholarship(scholarship_id: int, request: Request, db: Session = Depends(get_db)):
    """View scholarship details"""
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/login", status_code=303)
    
    scholarship = db.query(Scholarship).filter(
        Scholarship.id == scholarship_id,
        Scholarship.user_id == user.id
    ).first()
    
    if not scholarship:
        raise HTTPException(status_code=404, detail="Not found")
    
    reminders = db.query(ReminderLog).filter(ReminderLog.scholarship_id == scholarship_id).all()
    reminder_info = "<br>".join([f"{r.reminder_type} reminder sent on {r.sent_at.strftime('%Y-%m-%d %H:%M')}" for r in reminders])
    
    days_left = (scholarship.deadline_date - date.today()).days
    days_color = "red" if days_left <= 7 else "orange" if days_left <= 14 else "green"
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{scholarship.name} - Scholarship Tracker</title>
        <style>
            body {{ font-family: Arial, sans-serif; background: #f9f9f9; }}
            .navbar {{ background: #007bff; color: white; padding: 15px 20px; }}
            .container {{ max-width: 600px; margin: 20px auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            .info-row {{ margin-top: 15px; }}
            .label {{ font-weight: bold; color: #666; }}
            .value {{ margin-top: 5px; color: #333; }}
            a {{ color: #007bff; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
            .btn {{ display: inline-block; background: #007bff; color: white; padding: 10px 20px; border-radius: 4px; text-decoration: none; margin-right: 10px; margin-top: 20px; }}
            .btn:hover {{ background: #0056b3; }}
            .btn-danger {{ background: #dc3545; }}
            .btn-danger:hover {{ background: #c82333; }}
        </style>
    </head>
    <body>
        <div class="navbar">
            <h1>{scholarship.name}</h1>
        </div>
        <div class="container">
            <div class="info-row">
                <div class="label">Amount:</div>
                <div class="value">${scholarship.amount or 'Unknown'}</div>
            </div>
            <div class="info-row">
                <div class="label">Deadline:</div>
                <div class="value">{scholarship.deadline_date}</div>
            </div>
            <div class="info-row">
                <div class="label">Days Left:</div>
                <div class="value" style="color: {days_color}; font-size: 20px;"><strong>{days_left}</strong></div>
            </div>
            <div class="info-row">
                <div class="label">Status:</div>
                <div class="value">{scholarship.status}</div>
            </div>
            <div class="info-row">
                <div class="label">Notes:</div>
                <div class="value">{scholarship.notes or 'None'}</div>
            </div>
            <div class="info-row">
                <div class="label">Reminders Sent:</div>
                <div class="value">{reminder_info or 'None yet'}</div>
            </div>
            
            <a href="/scholarships/{scholarship_id}/edit" class="btn">Edit</a>
            <a href="/scholarships/{scholarship_id}/delete" class="btn btn-danger" onclick="return confirm('Delete this scholarship?')">Delete</a>
            <a href="/dashboard" class="btn" style="background: #6c757d;">Back to Dashboard</a>
        </div>
    </body>
    </html>
    """


@app.get("/scholarships/{scholarship_id}/edit", response_class=HTMLResponse)
async def edit_scholarship_page(scholarship_id: int, request: Request, db: Session = Depends(get_db)):
    """Edit scholarship form"""
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/login", status_code=303)
    
    scholarship = db.query(Scholarship).filter(
        Scholarship.id == scholarship_id,
        Scholarship.user_id == user.id
    ).first()
    
    if not scholarship:
        raise HTTPException(status_code=404, detail="Not found")
    
    status_options = """
        <option value="NOT_STARTED" {'selected' if scholarship.status == 'NOT_STARTED' else ''}>Not Started</option>
        <option value="IN_PROGRESS" {'selected' if scholarship.status == 'IN_PROGRESS' else ''}>In Progress</option>
        <option value="ESSAY_DRAFT" {'selected' if scholarship.status == 'ESSAY_DRAFT' else ''}>Essay Draft</option>
        <option value="SUBMITTED" {'selected' if scholarship.status == 'SUBMITTED' else ''}>Submitted</option>
        <option value="WON" {'selected' if scholarship.status == 'WON' else ''}>Won</option>
        <option value="LOST" {'selected' if scholarship.status == 'LOST' else ''}>Lost</option>
    """
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Edit Scholarship - Scholarship Tracker</title>
        <style>
            body {{ font-family: Arial, sans-serif; background: #f9f9f9; }}
            .navbar {{ background: #007bff; color: white; padding: 15px 20px; }}
            .container {{ max-width: 600px; margin: 20px auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            label {{ display: block; margin-top: 15px; font-weight: bold; }}
            input, select, textarea {{ width: 100%; padding: 10px; margin-top: 5px; font-size: 14px; border: 1px solid #ddd; border-radius: 4px; }}
            textarea {{ resize: vertical; min-height: 100px; }}
            button {{ background: #007bff; color: white; padding: 10px 20px; border: none; cursor: pointer; border-radius: 4px; margin-top: 20px; font-size: 16px; }}
            button:hover {{ background: #0056b3; }}
            .cancel {{ background: #6c757d; }}
            .cancel:hover {{ background: #5a6268; }}
        </style>
    </head>
    <body>
        <div class="navbar">
            <h1>Edit Scholarship</h1>
        </div>
        <div class="container">
            <form action="/scholarships/{scholarship_id}" method="post">
                <label>Scholarship Name</label>
                <input type="text" name="name" value="{scholarship.name}" required>
                
                <label>Amount (optional)</label>
                <input type="number" name="amount" value="{scholarship.amount or ''}" min="0">
                
                <label>Deadline Date</label>
                <input type="date" name="deadline_date" value="{scholarship.deadline_date}" required>
                
                <label>Status</label>
                <select name="status">
                    <option value="NOT_STARTED" {'selected' if scholarship.status == 'NOT_STARTED' else ''}>Not Started</option>
                    <option value="IN_PROGRESS" {'selected' if scholarship.status == 'IN_PROGRESS' else ''}>In Progress</option>
                    <option value="ESSAY_DRAFT" {'selected' if scholarship.status == 'ESSAY_DRAFT' else ''}>Essay Draft</option>
                    <option value="SUBMITTED" {'selected' if scholarship.status == 'SUBMITTED' else ''}>Submitted</option>
                    <option value="WON" {'selected' if scholarship.status == 'WON' else ''}>Won</option>
                    <option value="LOST" {'selected' if scholarship.status == 'LOST' else ''}>Lost</option>
                </select>
                
                <label>Notes (optional)</label>
                <textarea name="notes">{scholarship.notes or ''}</textarea>
                
                <button type="submit">Save Changes</button>
                <a href="/scholarships/{scholarship_id}"><button type="button" class="cancel">Cancel</button></a>
            </form>
        </div>
    </body>
    </html>
    """


@app.post("/scholarships/{scholarship_id}")
async def update_scholarship(scholarship_id: int, request: Request, db: Session = Depends(get_db)):
    """Update scholarship"""
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/login", status_code=303)
    
    scholarship = db.query(Scholarship).filter(
        Scholarship.id == scholarship_id,
        Scholarship.user_id == user.id
    ).first()
    
    if not scholarship:
        raise HTTPException(status_code=404, detail="Not found")
    
    form_data = await request.form()
    
    scholarship.name = form_data.get("name")
    scholarship.amount = int(form_data.get("amount")) if form_data.get("amount") else None
    scholarship.deadline_date = datetime.strptime(form_data.get("deadline_date"), "%Y-%m-%d").date()
    scholarship.status = form_data.get("status")
    scholarship.notes = form_data.get("notes")
    
    db.commit()
    
    return RedirectResponse(url=f"/scholarships/{scholarship_id}", status_code=303)


@app.get("/scholarships/{scholarship_id}/delete")
async def delete_scholarship(scholarship_id: int, request: Request, db: Session = Depends(get_db)):
    """Delete scholarship"""
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/login", status_code=303)
    
    scholarship = db.query(Scholarship).filter(
        Scholarship.id == scholarship_id,
        Scholarship.user_id == user.id
    ).first()
    
    if not scholarship:
        raise HTTPException(status_code=404, detail="Not found")
    
    db.delete(scholarship)
    db.commit()
    
    return RedirectResponse(url="/dashboard", status_code=303)


@app.get("/api/reminders/check")
async def check_reminders(db: Session = Depends(get_db)):
    """API endpoint to trigger reminder check (call this periodically)"""
    check_and_send_reminders(db)
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

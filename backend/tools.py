import sqlite3
import requests
from datetime import datetime
from langchain_core.tools import tool

# ==========================================
# 1. Database Setup (SQLite)
# ==========================================
def init_db():
    conn = sqlite3.connect('appointments.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            email TEXT NOT NULL,
            UNIQUE(date, time)
        )
    ''')
    conn.commit()
    conn.close()

# Initialize database when file runs
init_db()

# ==========================================
# 2. Mock Tools for LangGraph
# ==========================================

@tool
def check_availability(date: str) -> str:
    """Checks calendar availability for a given date (YYYY-MM-DD)."""
    conn = sqlite3.connect('appointments.db')
    cursor = conn.cursor()
    cursor.execute('SELECT time FROM appointments WHERE date = ?', (date,))
    booked_slots = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    # Assuming working hours are 9 AM to 5 PM
    all_slots = ["09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00"]
    available_slots = [slot for slot in all_slots if slot not in booked_slots]
    
    if not available_slots:
        return f"No slots available on {date}."
    return f"Available slots on {date}: {', '.join(available_slots)}"


@tool
def reserve_slot(date: str, time: str, email: str) -> str:
    """Reserves an appointment slot for the user."""
    try:
        conn = sqlite3.connect('appointments.db')
        cursor = conn.cursor()
        cursor.execute('INSERT INTO appointments (date, time, email) VALUES (?, ?, ?)', (date, time, email))
        conn.commit()
        conn.close()
        return "SUCCESS"
    except sqlite3.IntegrityError:
        return "FAILED_SLOT_TAKEN"
    except Exception as e:
        return f"ERROR: {str(e)}"


@tool
def send_booking_notification(email: str, date: str, time: str) -> str:
    """Sends a mock email/WhatsApp confirmation via Webhook."""
    # HR ko impress karne ke liye hum asal mein ek webhook trigger karenge!
    WEBHOOK_URL = "https://webhook.site/4d9c81bb-2a95-47ca-bf13-8f5556515928" 
    
    payload = {
        "event": "appointment_booked",
        "email": email,
        "date": date,
        "time": time,
        "message": f"Your appointment is confirmed for {date} at {time}."
    }
    
    try:
        response = requests.post(WEBHOOK_URL, json=payload)
        if response.status_code == 200:
            return "Notification sent successfully."
        else:
            return "Failed to send notification."
    except Exception as e:
        return f"Notification error: {str(e)}"
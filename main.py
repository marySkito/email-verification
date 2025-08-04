from fastapi import FastAPI, Form, HTTPException
import uuid
from email.message import EmailMessage
import aiosmtplib

app = FastAPI()

# Store users in memory (use DB in real project)
fake_db = {}

@app.post("/register")
async def register(email: str = Form(...), password: str = Form(...)):
    if email in fake_db:
        raise HTTPException(status_code=400, detail="Email already registered")

    token = str(uuid.uuid4())
    fake_db[email] = {"password": password, "is_verified": False, "token": token}

    # Send email
    await send_email(email, token)
    return {"message": "Check your email to verify"}

@app.get("/verify")
def verify_email(token: str):
    for email, user in fake_db.items():
        if user["token"] == token:
            user["is_verified"] = True
            return {"message": "Email verified!"}
    raise HTTPException(status_code=400, detail="Invalid or expired token")

async def send_email(to_email, token):
    message = EmailMessage()
    message["From"] = "youremail@gmail.com"
    message["To"] = to_email
    message["Subject"] = "Verify your email"
    message.set_content(f"Click this link: http://localhost:8000/verify?token={token}")

    await aiosmtplib.send(
        message,
        hostname="smtp.gmail.com",
        port=587,
        start_tls=True,
        username="youremail@gmail.com",
        password="your-app-password"  # use Gmail App Password
    )

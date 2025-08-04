# main.py
import uvicorn
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from passlib.context import CryptContext
import secrets
from typing import Dict

# Initialize FastAPI app
app = FastAPI()

# Password hashing context
# This is used to securely hash and verify user passwords.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- In-memory database (for demonstration purposes only) ---
# In a real-world application, you would replace this with a
# proper database like PostgreSQL, MySQL, or DynamoDB as mentioned in your
# project plan.
fake_db = {} # type: Dict[str, dict]

# --- Pydantic Models for Data Validation ---
# The Pydantic BaseModel is used to define the structure and data types
# of incoming request bodies and outgoing responses.

class UserIn(BaseModel):
    """Model for user registration input."""
    email: str
    password: str

class User(BaseModel):
    """Model for a user stored in our database."""
    email: str
    hashed_password: str
    is_verified: bool = False
    verification_token: str | None = None

# --- Helper Functions ---

def get_password_hash(password: str) -> str:
    """Hashes a password using bcrypt."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a password against a hash."""
    return pwd_context.verify(plain_password, hashed_password)

def generate_verification_token() -> str:
    """Generates a secure, URL-safe token."""
    return secrets.token_urlsafe(32)

# --- API Endpoints ---

@app.get("/", status_code=status.HTTP_200_OK)
async def root():
    """Root endpoint to confirm the API is running."""
    return {"message": "Welcome to the FastAPI Email Verification Service!"}

@app.post("/register", status_code=status.HTTP_201_CREATED)
async def register_user(user_in: UserIn):
    """
    Handles user registration.

    It creates a new user, generates a verification token, and simulates
    sending a verification email.
    """
    if user_in.email in fake_db:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered."
        )

    # Hash the user's password for secure storage
    hashed_password = get_password_hash(user_in.password)

    # Generate a unique verification token
    verification_token = generate_verification_token()

    # Store user data in our in-memory database
    fake_db[user_in.email] = {
        "hashed_password": hashed_password,
        "is_verified": False,
        "verification_token": verification_token
    }

    # --- Simulate sending a verification email ---
    # In a real application, you would use a service like SendGrid or
    # Mailgun here.
    verification_link = f"http://localhost:8000/verify-email/{verification_token}"
    print(f"Simulating email sent to {user_in.email}:")
    print(f"Please click the following link to verify your email: {verification_link}")

    return {"message": f"User {user_in.email} registered successfully. Check your email for a verification link."}

@app.get("/verify-email/{token}", status_code=status.HTTP_200_OK)
async def verify_email(token: str):
    """
    Verifies a user's email using a token.

    When the user clicks the link in their email, this endpoint is called.
    """
    # Search for a user with the provided token
    found_user = None
    for email, user_data in fake_db.items():
        if user_data.get("verification_token") == token:
            found_user = email
            break

    if not found_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid or expired verification token."
        )

    # Check if the user is already verified
    if fake_db[found_user]["is_verified"]:
        return {"message": "Email is already verified."}

    # Mark the user as verified
    fake_db[found_user]["is_verified"] = True
    # In a real app, you might also clear the token after use to prevent reuse.
    fake_db[found_user]["verification_token"] = None

    return {"message": f"Email for user {found_user} has been successfully verified!"}

# --- Server Startup ---
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)


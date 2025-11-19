from fastapi import FastAPI, APIRouter
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path

# Import routes
from routes import users, contact, newsletter, faq, remote_access, stats
from dependencies import close_database

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Create the main app without a prefix
app = FastAPI(title="Mikrotik Remote Access API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Root endpoint
@api_router.get("/")
async def root():
    return {
        "message": "Mikrotik Remote Access API",
        "version": "1.0.0",
        "endpoints": {
            "users": "/api/users",
            "contact": "/api/contact",
            "newsletter": "/api/newsletter",
            "faq": "/api/faq",
            "remote_access": "/api/remote-access",
            "stats": "/api/stats"
        }
    }

# Include all routers
api_router.include_router(users.router)
api_router.include_router(contact.router)
api_router.include_router(newsletter.router)
api_router.include_router(faq.router)
api_router.include_router(remote_access.router)
api_router.include_router(stats.router)

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_database()
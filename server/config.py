"""Settings, read from environment variables (or server/.env)."""
import os
import secrets
from datetime import timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

SERVER_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SERVER_DIR.parent
CLIENT_DIR = PROJECT_DIR / 'client'
DATABASE_DIR = PROJECT_DIR / 'database'

load_dotenv(SERVER_DIR / '.env')


def _flag(name):
    return os.getenv(name, '').strip().lower() in ('1', 'true', 'yes', 'on')


# DEBUG: auto-reload and detailed error pages - only on your own computer, never online.
# SECURE_COOKIES: the login cookie is only sent over https (set it when deployed).
DEBUG = _flag('DEBUG')
SECURE_COOKIES = _flag('SECURE_COOKIES')

# Pakistan Standard Time has no daylight saving, so a fixed offset is exact.
# MySQL's NOW() and every time sent to / from the browser use this zone.
PKT = timezone(timedelta(hours=5))
MYSQL_TIME_ZONE = '+05:00'

# Pickup times must fall inside opening hours (the checkout page uses the same: 8 AM - 10 PM)
OPENING_HOUR = 8
CLOSING_HOUR = 22

DB = {
    'host': os.getenv('DB_HOST', '127.0.0.1'),
    'port': int(os.getenv('DB_PORT', '3306')),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'campus_cafeteria'),
}
# Hosted databases (e.g. Aiven) need an encrypted connection checked against their certificate
if os.getenv('DB_SSL_CA'):
    DB['ssl'] = {'ca': os.getenv('DB_SSL_CA')}

SECRET_KEY = os.getenv('SECRET_KEY')
if not SECRET_KEY and SECURE_COOKIES:
    # Online, several server processes share the logins, so they need the same key
    raise SystemExit('SECRET_KEY must be set when the site is deployed')
if not SECRET_KEY:
    # Fine for development: everyone is logged out when the server restarts.
    SECRET_KEY = secrets.token_hex(32)
    print(' * SECRET_KEY not set - using a temporary one (logins reset on restart)')

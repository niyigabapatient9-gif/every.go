import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "instance" / "bus_booking.db"

SECRET_KEY = os.environ.get("SECRET_KEY", "rwanda-bus-booking-dev-secret-change-me")

COMPANY = {
    "name": "Rwanda Bus Booking",
    "slogan": "Safe • Fast • Reliable",
    "email": "support@rwandabus.rw",
    "phone": "+250 788 123 456",
    "address": "KN 4 Ave, Kigali, Rwanda",
}

# Primary colours used in CSS
COLORS = {
    "primary": "#075BEA",
    "navy": "#071B49",
    "yellow": "#FFD500",
    "light": "#EAF2FF",
}

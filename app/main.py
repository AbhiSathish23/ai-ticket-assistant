from app.config import app
from app.utils import seed_tickets
from app import routes as _routes  # noqa: F401

seed_tickets()

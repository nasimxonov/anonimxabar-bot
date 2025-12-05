# bot/handlers/__init__.py
from .start import router as start_router
from .link import router as link_router
from .message import router as message_router
from .admin import router as admin_router

__all__ = ["start_router", "link_router", "message_router", "admin_router"]

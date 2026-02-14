from app.middleware.cors import setup_cors
from app.middleware.trusted_host import setup_trusted_host
from app.middleware.logging_middleware import setup_logging_middleware

__all__ = ["setup_cors", "setup_trusted_host", "setup_logging_middleware"]

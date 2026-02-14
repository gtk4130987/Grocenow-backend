from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware

def setup_trusted_host(app: FastAPI):
    """Setup Trusted Host middleware."""
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1"]
    )

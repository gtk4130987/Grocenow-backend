import time
import logging
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response as StarletteResponse
import json
import uuid
from datetime import datetime
import asyncio
import motor.motor_asyncio  # Async MongoDB driver
from app.core.config import settings

logger = logging.getLogger(__name__)

MAX_LOG_BODY_SIZE = 1000  # limit body size in logs

# Configure your MongoDB client and collection here
MONGO_URI = settings.MONGODB_URL
MONGO_DB_NAME = settings.MONGODB_DB
MONGO_COLLECTION_NAME = "grocenow_logs"

mongo_client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
mongo_db = mongo_client[MONGO_DB_NAME]
mongo_collection = mongo_db[MONGO_COLLECTION_NAME]

async def save_log_to_mongo(log_record: dict):
    try:
        await mongo_collection.insert_one(log_record)
        logger.debug("✓ Log saved to MongoDB")
    except Exception as e:
        logger.error(f"✗ Failed to save log to MongoDB: {str(e)}")

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Request logging middleware with extended fields including MongoDB persistence."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()

        log_id = str(uuid.uuid4())
        method = request.method
        path = request.url.path
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        status_code = 500
        error = None
        user_id = None  # Populate based on your auth logic if available

        request_body_bytes = await request.body()

        async def receive():
            return {"type": "http.request", "body": request_body_bytes}
        request._receive = receive

        try:
            truncated_request_body = (
                request_body_bytes[:MAX_LOG_BODY_SIZE].decode("utf-8", errors="replace") +
                ("...[truncated]" if len(request_body_bytes) > MAX_LOG_BODY_SIZE else "")
            )
        except Exception:
            truncated_request_body = "<request body unparseable>"

        try:
            response = await call_next(request)
            status_code = response.status_code

            response_body = b""
            async for chunk in response.body_iterator:
                response_body += chunk

            response = Response(
                content=response_body,
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.media_type
            )

            truncated_response_body = (
                response_body[:MAX_LOG_BODY_SIZE].decode("utf-8", errors="replace") +
                ("...[truncated]" if len(response_body) > MAX_LOG_BODY_SIZE else "")
            )
        except Exception as e:
            error = str(e)
            logger.error(f"Error processing request: {error}")
            raise
        finally:
            duration = (time.time() - start_time) * 1000  # ms
            timestamp = datetime.utcnow().isoformat() + "Z"

            log_record = {
                "_id": log_id,
                "timestamp": timestamp,
                "method": method,
                "path": path,
                "status_code": status_code,
                "duration_ms": round(duration, 2),
                "user_id": user_id,
                "ip_address": client_ip,
                "user_agent": user_agent,
                "request_body": truncated_request_body,
                "response_body": truncated_response_body if 'truncated_response_body' in locals() else None,
                "error": error
            }
            asyncio.create_task(save_log_to_mongo(log_record))

        return response

def setup_logging_middleware(app):
    app.add_middleware(RequestLoggingMiddleware)

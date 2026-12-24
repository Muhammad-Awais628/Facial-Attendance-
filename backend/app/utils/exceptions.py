import logging

from fastapi import Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)


async def database_exception_handler(
    request: Request,
    exc: SQLAlchemyError
):
    logger.exception(
        "Database error occurred while processing %s %s",
        request.method,
        request.url.path
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Database Operation Failed"
        }
    )
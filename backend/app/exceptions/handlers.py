from fastapi import (
    FastAPI,
    Request,
    status
)

from fastapi.exceptions import RequestValidationError

from fastapi.responses import JSONResponse

from sqlalchemy.exc import SQLAlchemyError

from app.utils.logger import logger


def register_exception_handlers(app: FastAPI):


    # ==========================================
    # Validation Error
    # ==========================================

    @app.exception_handler(
        RequestValidationError
    )
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError
    ):

        logger.warning(
            f"Validation error: "
            f"{request.url}"
        )


        return JSONResponse(

            status_code=422,

            content={
                "success": False,
                "message": "Validation error",
                "errors": exc.errors()
            }
        )


    # ==========================================
    # Database Error
    # ==========================================

    @app.exception_handler(
        SQLAlchemyError
    )
    async def database_exception_handler(
        request: Request,
        exc: SQLAlchemyError
    ):

        logger.exception(
            f"Database error: "
            f"{request.url}"
        )


        return JSONResponse(

            status_code=500,

            content={
                "success": False,
                "message": "Database error"
            }
        )


    # ==========================================
    # Generic Error
    # ==========================================

    @app.exception_handler(
        Exception
    )
    async def general_exception_handler(
        request: Request,
        exc: Exception
    ):

        logger.exception(
            f"Unhandled error: "
            f"{request.url}"
        )


        return JSONResponse(

            status_code=500,

            content={
                "success": False,
                "message": "Internal server error"
            }
        )
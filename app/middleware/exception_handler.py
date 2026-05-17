import json
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from app.middleware.exceptions import (
    NotFoundException, BusinessRuleException, DuplicateEntryException,
    ValidationException, PaymentFailedException, ReservationConflictException,
    TrainScheduleConflictException, EmailSendFailedException,
)

logger = logging.getLogger(__name__)


class ExceptionHandlingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        try:
            return await call_next(request)
        except Exception as exc:
            logger.error("Unhandled exception: %s", exc, exc_info=True)
            return self._build_response(exc)

    @staticmethod
    def _build_response(exc: Exception) -> Response:
        status_map = {
            NotFoundException: (404, str(exc)),
            ValidationException: (400, str(exc)),
            DuplicateEntryException: (409, str(exc)),
            BusinessRuleException: (422, str(exc)),
            PaymentFailedException: (402, str(exc)),
            ReservationConflictException: (409, str(exc)),
            TrainScheduleConflictException: (409, str(exc)),
            EmailSendFailedException: (500, "Failed to send confirmation email."),
        }
        for exc_type, (status_code, message) in status_map.items():
            if isinstance(exc, exc_type):
                break
        else:
            status_code, message = 500, "An unexpected error occurred. Please try again later."

        payload = json.dumps({"status_code": status_code, "message": message})
        return Response(content=payload, status_code=status_code, media_type="application/json")

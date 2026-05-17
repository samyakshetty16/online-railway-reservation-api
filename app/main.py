from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from app.config import settings
from app.database import Base, engine
from app.middleware.exception_handler import ExceptionHandlingMiddleware
from app.routers.auth_router import router as auth_router
from app.routers.admin_router import router as admin_router
from app.routers.passenger_router import router as passenger_router

# Create all tables
Base.metadata.create_all(bind=engine)


class AliasedJSONResponse(JSONResponse):
    """Serializes Pydantic models using their aliases (e.g. class_ → class)."""
    def render(self, content) -> bytes:
        if isinstance(content, BaseModel):
            content = content.model_dump(by_alias=True, mode="json")
        elif isinstance(content, list):
            content = [
                item.model_dump(by_alias=True, mode="json") if isinstance(item, BaseModel) else item
                for item in content
            ]
        return super().render(content)


app = FastAPI(
    title="Online Railway Reservation API",
    version="1.0",
    docs_url="/swagger",
    default_response_class=AliasedJSONResponse,
)

# Exception handling middleware
app.add_middleware(ExceptionHandlingMiddleware)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(passenger_router)

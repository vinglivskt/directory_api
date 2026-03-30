from fastapi import FastAPI
from fastapi import Depends

from app.api.router import api_router
from app.core.config import settings
from app.core.security import ApiKeyDep

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.API_V1_PREFIX,
    debug=settings.DEBUG,
    swagger_ui_parameters={"persistAuthorization": True},
)


@app.get("/health", tags=["service"])
def health(_: str = Depends(ApiKeyDep)) -> dict[str, str]:
    return {"status": "ok"}


app.include_router(api_router)

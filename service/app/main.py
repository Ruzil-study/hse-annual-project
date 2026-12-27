from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.routers import auth, experiments, info

app = FastAPI(
    title="Fraud Experiments API",
    version="1.0.0",
    description="Эксперименты по обнаружению мошеннических транзакций",
)
app.include_router(info.router)
app.include_router(auth.router)
app.include_router(experiments.router)


@app.exception_handler(RequestValidationError)
def handle_validation_error(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    detail = [
        {"type": item["type"], "loc": item["loc"], "msg": item["msg"]}
        for item in error.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detail})

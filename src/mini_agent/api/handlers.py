from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from uuid import uuid4
from loguru import logger

from mini_agent.api.schemas import ErrorResponse
from mini_agent.errors import ModelProtocolError, ModelResponseError, ModelTimeoutError, ModelUnavailableError

async def handle_run_timeout(request: Request, exc: Exception) -> JSONResponse:
    error = ErrorResponse(
        request_id=request.state.request_id,
        error='model_timeout',
        detail = 'The agent run timed out'
    )

    return JSONResponse(
        content=error.model_dump(),
        status_code=504
    )

async def handle_response_error(request: Request, exc: Exception) -> JSONResponse:
    error = ErrorResponse(
        request_id=request.state.request_id,
        error='model_bad_response',
        detail = "Missing strucutre or malformed output"
    )

    return JSONResponse(
        content=error.model_dump(),
        status_code=502
    )

async def handle_model_unvailable(request: Request, exc: Exception) -> JSONResponse:
    error = ErrorResponse(
        request_id=request.state.request_id,
        error='model_unavailable',
        detail = "Model is not reachable, or server return 5xx"
    )

    return JSONResponse(
        content=error.model_dump(),
        status_code=503
    )

async def handle_model_protocol(request: Request, exc: Exception) -> JSONResponse:
    error = ErrorResponse(
        request_id=request.state.request_id,
        error='model_protocol_error',
        detail = "Invalide Model Response such as invalid JSON, unknown tool name, fail pydantic schema"
    )

    return JSONResponse(
        content=error.model_dump(),
        status_code=502
    )

async def handle_internal_error(request: Request, exc: Exception) -> JSONResponse:

    request_id = getattr(request.state, "request_id", None) or uuid4().hex

    error = ErrorResponse(
        request_id= request_id,
        error='internal_error',
        detail = "App internal error"
    )
    logger.exception("Unhandled request error (request_id={})", request_id)
    return JSONResponse(
        content=error.model_dump(),
        status_code=500
    )

def register_handlers(app : FastAPI) -> None:
    app.add_exception_handler(TimeoutError, handle_run_timeout)
    app.add_exception_handler(ModelTimeoutError, handle_run_timeout)
    app.add_exception_handler(ModelUnavailableError, handle_model_unvailable)
    app.add_exception_handler(ModelResponseError, handle_response_error)
    app.add_exception_handler(ModelProtocolError, handle_model_protocol)
    app.add_exception_handler(Exception, handle_internal_error)
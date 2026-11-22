from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from uuid import uuid4
import asyncio

from mini_agent.api.schemas import RunResponse, RunRequest
from mini_agent.api.schemas import ErrorResponse

router = APIRouter()

@router.get('/health') 
def health() -> dict[str,str]:
    return {
        "status":"ok"
    }

@router.get('/ready')
async def ready(request : Request) -> JSONResponse:
    status = await request.app.state.llm.is_ready()
    if status:
        return JSONResponse(
            {"status":"ready"},
            status_code=200
        )

    else:
        return JSONResponse(
            {"status":"not_ready"},
            status_code=503
        )

@router.post("/v1/agent/run", response_model=RunResponse)
async def run_agent(request : Request, body:RunRequest):
    request.state.request_id = uuid4().hex
    slots = request.app.state.slots
    settings = request.app.state.settings
    try:
        async with asyncio.timeout(settings.queue_wait_seconds):
            await slots.acquire()
    except TimeoutError:
        error = ErrorResponse(
            request_id= request.state.request_id,
            error='overloaded',
            detail= 'wait for sometime before sending new request'
        )

        return JSONResponse(
            content=error.model_dump(),
            status_code = 503,
            headers={'Retry-After':'1'}
        )

    try:
        async with asyncio.timeout(request.app.state.settings.request_timeout_seconds):
            result = await request.app.state.agent.run_agent(body.message)
    finally:
        slots.release()
    
    if result.answer is not None:
        output = RunResponse(
            request_id=request.state.request_id,
            status = 'success',
            answer=result.answer,
            termination=result.termination,
            tool_calls=result.tool_calls
        )

    else : 
        output = RunResponse(
            request_id=request.state.request_id,
            status = 'incomplete',
            answer=None,
            termination=result.termination,
            tool_calls=result.tool_calls
        )

    return output
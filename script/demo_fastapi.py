from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from uuid import uuid4
import asyncio

@asynccontextmanager
async def lifespan(app: FastAPI):
    print('startup')
    try:
        app.state.startup_id = uuid4().hex[:8]
        app.state.run_slots = asyncio.Semaphore(1)
        print(f'startup id {app.state.startup_id}')
        yield
    finally:
        print('shutdown')


app = FastAPI(lifespan=lifespan)

@app.get('/health')
def health(request: Request):
    print('handling /health')
    return {'startup_id': request.app.state.startup_id}

@app.get('/slow')
async def slow(request : Request):
    print('request arrived')
    slots = request.app.state.run_slots
    try:
        async with asyncio.timeout(1):
            await slots.acquire()
    except TimeoutError:
        return JSONResponse(
            {'error':'overloaded'},
            status_code = 503,
            headers = {'Retry-After' : "1"}
        )

    try:
        async with asyncio.timeout(2):
            print('got a permit, starting work')
            await asyncio.sleep(1)
        return {'status' : 'finished'}
    except TimeoutError:
        return JSONResponse(
            {'error' : 'work_timed_out'}, status_code=504
        )
    finally:
        slots.release()
        print('returned the permit')

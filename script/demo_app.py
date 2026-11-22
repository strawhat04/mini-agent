from fastapi import FastAPI
import uvicorn


def create_app(label : str) -> FastAPI:
    print(f'creating {label}')

    app = FastAPI()

    @app.get('/health')
    async def health():
        return {
            'status' : 'ok'
        }

    return app


app = create_app('practice')

uvicorn.run(app=app,  host="127.0.0.1", port=8000)
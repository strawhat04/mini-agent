from fastapi import FastAPI
from contextlib import asynccontextmanager
from loguru import logger
from httpx import AsyncClient, Timeout
import asyncio

from mini_agent.settings import Settings
from mini_agent.llm.ollama import OllamaLLM
from mini_agent.api.routes import router
from mini_agent.agent.agent import MiniAgent
from mini_agent.tools.registry import build_registry
from mini_agent.domain.policy import Policy 
from mini_agent.domain.tools import RegisteredTool
from mini_agent.api.handlers import register_handlers

def start_agent(llm : OllamaLLM, registry : dict[str, RegisteredTool], policy : Policy, max_iterations : int):
    return MiniAgent(llm, registry, policy, max_iterations)


def create_app(settings: Settings | None = None, llm : OllamaLLM  | None = None) -> FastAPI:
    settings = Settings() if settings is None else settings
    
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        registery = build_registry()
        policy = Policy(frozenset(registery.keys()))
        app.state.slots = asyncio.Semaphore(settings.max_concurrent_runs)
        app.state.settings = settings
        if llm is not None:
            app.state.llm = llm
            app.state.agent = start_agent(app.state.llm,registery, policy, settings.agent_max_iterations)
            yield
             
        else: 
            timeout = Timeout(
                read=settings.ollama_timeout_seconds,
                connect=3,
                write=5,
                pool=5
            )
            async with AsyncClient(timeout=timeout) as client:
                logger.info('Initiating httpx client')
                app.state.llm = OllamaLLM(
                    client=client, settings=settings
                )
                app.state.agent = start_agent(app.state.llm,registery, policy, settings.agent_max_iterations)
                yield
    app = FastAPI(lifespan=lifespan)

    app.include_router(router=router)
    register_handlers(app)
    return app


    



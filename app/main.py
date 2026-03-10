from fastapi import FastAPI

from app.controller.DocsController import router
app = FastAPI()

app.include_router(router)

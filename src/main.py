from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from infrastructure.config import env
from presentation.api.routes import users
from presentation.api.exception_handlers import register_exception_handlers

app = FastAPI()
register_exception_handlers(app)

origins = env.CORS_ORIGINS

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)


@app.get("/")
def root():
    return {"message": "Hello world!"}

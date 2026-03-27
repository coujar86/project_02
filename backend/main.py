import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import user, topic, vote, comment, reply, like, payment, _debug
from app.core.logging import setup_logging
from app.core.lifespan import lifespan

# dotenv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".env"))
# load_dotenv(dotenv_path=dotenv_path)

setup_logging()
app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # expose_headers=["*"],
)

app.include_router(user.router)
app.include_router(topic.router)
app.include_router(vote.router)
app.include_router(comment.router)
app.include_router(reply.router)
app.include_router(like.router)
app.include_router(payment.router)
app.include_router(_debug.router)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

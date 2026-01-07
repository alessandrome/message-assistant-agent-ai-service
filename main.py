from dotenv import load_dotenv
from fastapi import FastAPI
from agent import agent


load_dotenv(verbose=True)

app = FastAPI()


@app.get("/webhook/intranet/agent")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

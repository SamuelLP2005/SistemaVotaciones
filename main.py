from fastapi import FastAPI
from routers import voters
app=FastAPI()

app.include_router(voters.router)
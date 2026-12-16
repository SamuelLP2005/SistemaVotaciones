from fastapi import FastAPI
from routers import voters, candidates, votes
app=FastAPI()

app.include_router(voters.router)
app.include_router(candidates.router)
app.include_router(votes.router)
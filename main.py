from fastapi import FastAPI, Depends
from routers import voters, candidates, votes
import auth

app = FastAPI(title="Sistema de Votaciones")

proteger = [Depends(auth.verificar_token)]

app.include_router(auth.router)
app.include_router(voters.router, dependencies=proteger)
app.include_router(candidates.router, dependencies=proteger)
app.include_router(votes.router, dependencies=proteger)
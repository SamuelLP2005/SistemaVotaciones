from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from database import get_db
import models, schemas

router = APIRouter(prefix="/votes", tags=["Votes"])


@router.post("", response_model=schemas.VoteOut, status_code=201)
def emitir_voto(datos: schemas.VoteCreate, db: Session = Depends(get_db)):
    # with_for_update bloquea la fila: dos peticiones simultáneas no pueden votar a la vez
    voter = db.query(models.voters).filter(
        models.voters.id == datos.voter_id
    ).with_for_update().first()
    if not voter:
        raise HTTPException(status_code=404, detail="Votante no encontrado")

    candidate = db.query(models.candidates).filter(
        models.candidates.id == datos.candidate_id
    ).with_for_update().first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")

    if voter.has_voted:
        raise HTTPException(status_code=409, detail="El votante ya emitió su voto")

    try:
        voto = models.votes(voter_id=voter.id, candidate_id=candidate.id)
        db.add(voto)
        voter.has_voted = True
        candidate.votes += 1
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="El votante ya emitió su voto")

    db.refresh(voto)
    return voto


@router.get("", response_model=List[schemas.VoteOut])
def listar_votos(db: Session = Depends(get_db)):
    return db.query(models.votes).all()


@router.get("/statistics", response_model=schemas.StatisticsOut)
def estadisticas(db: Session = Depends(get_db)):
    total_votes = db.query(func.count(models.votes.id)).scalar()
    total_voters = db.query(func.count(models.voters.id)).filter(
        models.voters.has_voted.is_(True)
    ).scalar()

    candidatos = db.query(models.candidates).all()
    detalle = [
        schemas.CandidateStats(
            candidate_id=c.id,
            name=c.name,
            party=c.party,
            votes=c.votes,
            percentage=round(c.votes * 100 / total_votes, 2) if total_votes else 0.0,
        )
        for c in candidatos
    ]
    return schemas.StatisticsOut(
        total_votes=total_votes,
        total_voters_who_voted=total_voters,
        candidates=detalle,
    )
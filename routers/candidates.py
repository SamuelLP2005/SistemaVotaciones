from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
import models, schemas

router = APIRouter(prefix="/candidates", tags=["Candidates"])


@router.post("", response_model=schemas.CandidateOut, status_code=201)
def crear_candidate(datos: schemas.CandidateCreate, db: Session = Depends(get_db)):
    es_votante = db.query(models.voters).filter(
        func.lower(models.voters.name) == datos.name.strip().lower()
    ).first()
    if es_votante:
        raise HTTPException(status_code=409, detail="Un votante no puede registrarse como candidato")

    nuevo = models.candidates(name=datos.name.strip(), party=datos.party)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo


@router.get("", response_model=List[schemas.CandidateOut])
def listar_candidates(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    party: str | None = None,
    db: Session = Depends(get_db),
):
    consulta = db.query(models.candidates)
    if party:
        consulta = consulta.filter(func.lower(models.candidates.party) == party.strip().lower())
    return consulta.offset(skip).limit(limit).all()


@router.get("/{candidate_id}", response_model=schemas.CandidateOut)
def obtener_candidate(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(models.candidates).filter(models.candidates.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")
    return candidate


@router.delete("/{candidate_id}", status_code=204)
def eliminar_candidate(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(models.candidates).filter(models.candidates.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")
    if candidate.votes > 0:
        raise HTTPException(status_code=409, detail="No se puede eliminar un candidato que ya tiene votos")
    db.delete(candidate)
    db.commit()
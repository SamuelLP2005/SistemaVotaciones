from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
import models, schemas

router = APIRouter(prefix="/voters", tags=["Voters"])


@router.post("", response_model=schemas.VoterOut, status_code=201)
def crear_voter(datos: schemas.VoterCreate, db: Session = Depends(get_db)):
    existente = db.query(models.voters).filter(models.voters.email == datos.email).first()
    if existente:
        raise HTTPException(status_code=409, detail="El correo ya está registrado")

    es_candidato = db.query(models.candidates).filter(
        func.lower(models.candidates.name) == datos.name.strip().lower()
    ).first()
    if es_candidato:
        raise HTTPException(status_code=409, detail="Un candidato no puede registrarse como votante")

    nuevo = models.voters(name=datos.name.strip(), email=datos.email)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo


@router.get("", response_model=List[schemas.VoterOut])
def listar_voters(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    has_voted: bool | None = None,
    db: Session = Depends(get_db),
):
    consulta = db.query(models.voters)
    if has_voted is not None:
        consulta = consulta.filter(models.voters.has_voted == has_voted)
    return consulta.offset(skip).limit(limit).all()


@router.get("/{voter_id}", response_model=schemas.VoterOut)
def obtener_voter(voter_id: int, db: Session = Depends(get_db)):
    voter = db.query(models.voters).filter(models.voters.id == voter_id).first()
    if not voter:
        raise HTTPException(status_code=404, detail="Votante no encontrado")
    return voter


@router.delete("/{voter_id}", status_code=204)
def eliminar_voter(voter_id: int, db: Session = Depends(get_db)):
    voter = db.query(models.voters).filter(models.voters.id == voter_id).first()
    if not voter:
        raise HTTPException(status_code=404, detail="Votante no encontrado")
    if voter.has_voted:
        raise HTTPException(status_code=409, detail="No se puede eliminar un votante que ya votó")
    db.delete(voter)
    db.commit()
from fastapi import FastAPI, Depends, HTTPException
from app.database import engine
from app import models
from sqlalchemy.orm import Session
from app.database import get_db
from app import schemas

models.Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.get("/")
def root():
    return {"mensaje": "Bienvenido a EventMaster API"}


# -------------------------
# RECINTOS
# -------------------------
@app.post("/recintos/", response_model=schemas.RecintoRead)
def crear_recinto(recinto: schemas.RecintoCreate, db: Session = Depends(get_db)):
    nuevo_recinto = models.Recinto(**recinto.model_dump())

    db.add(nuevo_recinto)
    db.commit()
    db.refresh(nuevo_recinto)

    return nuevo_recinto


@app.get("/recintos/", response_model=list[schemas.RecintoRead])
def listar_recintos(db: Session = Depends(get_db)):
    return db.query(models.Recinto).all()


@app.get("/recintos/{recinto_id}", response_model=schemas.RecintoRead)
def obtener_recinto(recinto_id: int, db: Session = Depends(get_db)):
    recinto = db.query(models.Recinto).filter(models.Recinto.id == recinto_id).first()

    if not recinto:
        raise HTTPException(status_code=404, detail="Recinto no encontrado")

    return recinto


@app.put("/recintos/{recinto_id}", response_model=schemas.RecintoRead)
def actualizar_recinto(recinto_id: int, datos: schemas.RecintoUpdate, db: Session = Depends(get_db)):
    recinto = db.query(models.Recinto).filter(models.Recinto.id == recinto_id).first()

    if not recinto:
        raise HTTPException(status_code=404, detail="Recinto no encontrado")

    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(recinto, campo, valor)

    db.commit()
    db.refresh(recinto)

    return recinto


@app.delete("/recintos/{recinto_id}")
def eliminar_recinto(recinto_id: int, db: Session = Depends(get_db)):
    recinto = db.query(models.Recinto).filter(models.Recinto.id == recinto_id).first()

    if not recinto:
        raise HTTPException(status_code=404, detail="Recinto no encontrado")

    db.delete(recinto)
    db.commit()

    return {"mensaje": "Recinto eliminado correctamente"}


# -------------------------
# EVENTOS
# -------------------------
@app.post("/eventos/", response_model=schemas.EventoRead)
def crear_evento(evento: schemas.EventoCreate, db: Session = Depends(get_db)):

    # Verificar que el recinto existe
    recinto = db.query(models.Recinto).filter(
        models.Recinto.id == evento.recinto_id
    ).first()

    if not recinto:
        raise HTTPException(status_code=404, detail="Recinto no encontrado")

    nuevo_evento = models.Evento(**evento.model_dump())

    db.add(nuevo_evento)
    db.commit()
    db.refresh(nuevo_evento)

    return nuevo_evento


@app.get("/eventos/", response_model=list[schemas.EventoRead])
def listar_eventos(ciudad: str = None, db: Session = Depends(get_db)):
    # Unimos las tablas
    query = db.query(models.Evento).join(models.Recinto)

    if ciudad:
        # Filtramos por el campo 'ciudad' de la tabla 'Recinto'
        query = query.filter(models.Recinto.ciudad.ilike(f"%{ciudad}%"))

    return query.all()


@app.patch("/eventos/{evento_id}/comprar", response_model=schemas.EventoRead)
def comprar_tickets(evento_id: int, datos: schemas.CompraTickets, db: Session = Depends(get_db)):

    evento = db.query(models.Evento).filter(
        models.Evento.id == evento_id
    ).first()

    if not evento:
        raise HTTPException(status_code=404, detail="Evento no encontrado")

    recinto = evento.recinto  # gracias a relationship

    if evento.tickets_vendidos + datos.cantidad > recinto.capacidad:
        raise HTTPException(status_code=400, detail="Aforo insuficiente en el recinto")

    evento.tickets_vendidos += datos.cantidad

    db.commit()
    db.refresh(evento)

    return evento
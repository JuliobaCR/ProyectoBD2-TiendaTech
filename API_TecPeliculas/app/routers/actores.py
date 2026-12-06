"""Operaciones CRUD sobre la tabla dbo.ACTOR."""
from fastapi import APIRouter, HTTPException, Query

import db
from schemas import ActorActualizar, ActorCrear, ActorRespuesta

router = APIRouter(prefix="/api/actores", tags=["Actores"])

_COLUMNAS = "IdActor, RTRIM(Nombre) AS Nombre, RTRIM(Pais) AS Pais, Nacimiento"


@router.get("", response_model=list[ActorRespuesta], summary="Listar actores")
def listar(
    nombre: str | None = Query(None, description="Filtra por nombre (coincidencia parcial)."),
    pais: str | None = Query(None, description="Filtra por país (coincidencia parcial)."),
):
    sql = f"SELECT {_COLUMNAS} FROM dbo.ACTOR WHERE 1 = 1"
    params: list = []
    if nombre:
        sql += " AND Nombre LIKE ?"
        params.append(f"%{nombre}%")
    if pais:
        sql += " AND Pais LIKE ?"
        params.append(f"%{pais}%")
    sql += " ORDER BY IdActor"
    return db.consultar(sql, params)


@router.get("/{id_actor}", response_model=ActorRespuesta, summary="Obtener un actor")
def obtener(id_actor: int):
    fila = db.consultar_uno(f"SELECT {_COLUMNAS} FROM dbo.ACTOR WHERE IdActor = ?", [id_actor])
    if fila is None:
        raise HTTPException(status_code=404, detail="Actor no encontrado.")
    return fila


@router.post("", response_model=ActorRespuesta, status_code=201, summary="Crear un actor")
def crear(actor: ActorCrear):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.ACTOR WHERE IdActor = ?", [actor.IdActor]):
        raise HTTPException(status_code=409, detail=f"Ya existe un actor con IdActor {actor.IdActor}.")
    db.ejecutar(
        "INSERT INTO dbo.ACTOR (IdActor, Nombre, Pais, Nacimiento) VALUES (?, ?, ?, ?)",
        [actor.IdActor, actor.Nombre, actor.Pais, actor.Nacimiento],
    )
    return obtener(actor.IdActor)


@router.put("/{id_actor}", response_model=ActorRespuesta, summary="Actualizar un actor")
def actualizar(id_actor: int, cambios: ActorActualizar):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.ACTOR WHERE IdActor = ?", [id_actor]) is None:
        raise HTTPException(status_code=404, detail="Actor no encontrado.")
    datos = cambios.model_dump(exclude_unset=True)
    if not datos:
        raise HTTPException(status_code=400, detail="No se envió ningún campo para actualizar.")
    asignaciones = ", ".join(f"{columna} = ?" for columna in datos)
    db.ejecutar(
        f"UPDATE dbo.ACTOR SET {asignaciones} WHERE IdActor = ?",
        [*datos.values(), id_actor],
    )
    return obtener(id_actor)


@router.delete("/{id_actor}", status_code=204, summary="Eliminar un actor")
def eliminar(id_actor: int):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.ACTOR WHERE IdActor = ?", [id_actor]) is None:
        raise HTTPException(status_code=404, detail="Actor no encontrado.")
    db.ejecutar("DELETE FROM dbo.ACTOR WHERE IdActor = ?", [id_actor])

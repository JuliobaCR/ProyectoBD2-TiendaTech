"""Operaciones CRUD sobre la tabla dbo.REPARTO.

La clave natural es compuesta: (IdPelicula, IdActor).
"""
from fastapi import APIRouter, HTTPException, Query

import db
from schemas import RepartoActualizar, RepartoCrear, RepartoRespuesta

router = APIRouter(prefix="/api/reparto", tags=["Reparto"])

_COLUMNAS = "IdPelicula, IdActor, RTRIM(Personaje) AS Personaje, Calificacion"


@router.get("", response_model=list[RepartoRespuesta], summary="Listar reparto")
def listar(
    id_pelicula: int | None = Query(None, description="Filtra por IdPelicula."),
    id_actor: int | None = Query(None, description="Filtra por IdActor."),
):
    sql = f"SELECT {_COLUMNAS} FROM dbo.REPARTO WHERE 1 = 1"
    params: list = []
    if id_pelicula is not None:
        sql += " AND IdPelicula = ?"
        params.append(id_pelicula)
    if id_actor is not None:
        sql += " AND IdActor = ?"
        params.append(id_actor)
    sql += " ORDER BY IdPelicula, IdActor"
    return db.consultar(sql, params)


@router.get("/{id_pelicula}/{id_actor}", response_model=RepartoRespuesta, summary="Obtener una participación")
def obtener(id_pelicula: int, id_actor: int):
    fila = db.consultar_uno(
        f"SELECT {_COLUMNAS} FROM dbo.REPARTO WHERE IdPelicula = ? AND IdActor = ?",
        [id_pelicula, id_actor],
    )
    if fila is None:
        raise HTTPException(status_code=404, detail="Participación no encontrada.")
    return fila


@router.post("", response_model=RepartoRespuesta, status_code=201, summary="Registrar una participación")
def crear(reparto: RepartoCrear):
    existente = db.consultar_uno(
        "SELECT 1 AS x FROM dbo.REPARTO WHERE IdPelicula = ? AND IdActor = ?",
        [reparto.IdPelicula, reparto.IdActor],
    )
    if existente:
        raise HTTPException(
            status_code=409,
            detail=f"Ya existe reparto para la película {reparto.IdPelicula} y el actor {reparto.IdActor}.",
        )
    db.ejecutar(
        "INSERT INTO dbo.REPARTO (IdPelicula, IdActor, Personaje, Calificacion) VALUES (?, ?, ?, ?)",
        [reparto.IdPelicula, reparto.IdActor, reparto.Personaje, reparto.Calificacion],
    )
    return obtener(reparto.IdPelicula, reparto.IdActor)


@router.put("/{id_pelicula}/{id_actor}", response_model=RepartoRespuesta, summary="Actualizar una participación")
def actualizar(id_pelicula: int, id_actor: int, cambios: RepartoActualizar):
    existente = db.consultar_uno(
        "SELECT 1 AS x FROM dbo.REPARTO WHERE IdPelicula = ? AND IdActor = ?",
        [id_pelicula, id_actor],
    )
    if existente is None:
        raise HTTPException(status_code=404, detail="Participación no encontrada.")
    datos = cambios.model_dump(exclude_unset=True)
    if not datos:
        raise HTTPException(status_code=400, detail="No se envió ningún campo para actualizar.")
    asignaciones = ", ".join(f"{columna} = ?" for columna in datos)
    db.ejecutar(
        f"UPDATE dbo.REPARTO SET {asignaciones} WHERE IdPelicula = ? AND IdActor = ?",
        [*datos.values(), id_pelicula, id_actor],
    )
    return obtener(id_pelicula, id_actor)


@router.delete("/{id_pelicula}/{id_actor}", status_code=204, summary="Eliminar una participación")
def eliminar(id_pelicula: int, id_actor: int):
    existente = db.consultar_uno(
        "SELECT 1 AS x FROM dbo.REPARTO WHERE IdPelicula = ? AND IdActor = ?",
        [id_pelicula, id_actor],
    )
    if existente is None:
        raise HTTPException(status_code=404, detail="Participación no encontrada.")
    db.ejecutar("DELETE FROM dbo.REPARTO WHERE IdPelicula = ? AND IdActor = ?", [id_pelicula, id_actor])

"""Operaciones CRUD sobre la tabla dbo.DIRECTOR."""
from fastapi import APIRouter, HTTPException, Query

import db
from schemas import DirectorActualizar, DirectorCrear, DirectorRespuesta

router = APIRouter(prefix="/api/directores", tags=["Directores"])

_COLUMNAS = "IdDirector, Nombre, Pais"


@router.get("", response_model=list[DirectorRespuesta], summary="Listar directores")
def listar(
    nombre: str | None = Query(None, description="Filtra por nombre (coincidencia parcial)."),
    pais: str | None = Query(None, description="Filtra por país (coincidencia parcial)."),
):
    sql = f"SELECT {_COLUMNAS} FROM dbo.DIRECTOR WHERE 1 = 1"
    params: list = []
    if nombre:
        sql += " AND Nombre LIKE ?"
        params.append(f"%{nombre}%")
    if pais:
        sql += " AND Pais LIKE ?"
        params.append(f"%{pais}%")
    sql += " ORDER BY IdDirector"
    return db.consultar(sql, params)


@router.get("/{id_director}", response_model=DirectorRespuesta, summary="Obtener un director")
def obtener(id_director: int):
    fila = db.consultar_uno(f"SELECT {_COLUMNAS} FROM dbo.DIRECTOR WHERE IdDirector = ?", [id_director])
    if fila is None:
        raise HTTPException(status_code=404, detail="Director no encontrado.")
    return fila


@router.post("", response_model=DirectorRespuesta, status_code=201, summary="Crear un director")
def crear(director: DirectorCrear):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.DIRECTOR WHERE IdDirector = ?", [director.IdDirector]):
        raise HTTPException(status_code=409, detail=f"Ya existe un director con IdDirector {director.IdDirector}.")
    db.ejecutar(
        "INSERT INTO dbo.DIRECTOR (IdDirector, Nombre, Pais) VALUES (?, ?, ?)",
        [director.IdDirector, director.Nombre, director.Pais],
    )
    return obtener(director.IdDirector)


@router.put("/{id_director}", response_model=DirectorRespuesta, summary="Actualizar un director")
def actualizar(id_director: int, cambios: DirectorActualizar):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.DIRECTOR WHERE IdDirector = ?", [id_director]) is None:
        raise HTTPException(status_code=404, detail="Director no encontrado.")
    datos = cambios.model_dump(exclude_unset=True)
    if not datos:
        raise HTTPException(status_code=400, detail="No se envió ningún campo para actualizar.")
    asignaciones = ", ".join(f"{columna} = ?" for columna in datos)
    db.ejecutar(
        f"UPDATE dbo.DIRECTOR SET {asignaciones} WHERE IdDirector = ?",
        [*datos.values(), id_director],
    )
    return obtener(id_director)


@router.delete("/{id_director}", status_code=204, summary="Eliminar un director")
def eliminar(id_director: int):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.DIRECTOR WHERE IdDirector = ?", [id_director]) is None:
        raise HTTPException(status_code=404, detail="Director no encontrado.")
    db.ejecutar("DELETE FROM dbo.DIRECTOR WHERE IdDirector = ?", [id_director])

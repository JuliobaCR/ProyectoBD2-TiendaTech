"""Operaciones CRUD sobre la tabla dbo.GENERO."""
from fastapi import APIRouter, HTTPException, Query

import db
from schemas import GeneroActualizar, GeneroCrear, GeneroRespuesta

router = APIRouter(prefix="/api/generos", tags=["Géneros"])

_COLUMNAS = "IdGenero, RTRIM(Nombre) AS Nombre"


@router.get("", response_model=list[GeneroRespuesta], summary="Listar géneros")
def listar(nombre: str | None = Query(None, description="Filtra por nombre (coincidencia parcial).")):
    sql = f"SELECT {_COLUMNAS} FROM dbo.GENERO WHERE 1 = 1"
    params: list = []
    if nombre:
        sql += " AND Nombre LIKE ?"
        params.append(f"%{nombre}%")
    sql += " ORDER BY IdGenero"
    return db.consultar(sql, params)


@router.get("/{id_genero}", response_model=GeneroRespuesta, summary="Obtener un género")
def obtener(id_genero: int):
    fila = db.consultar_uno(f"SELECT {_COLUMNAS} FROM dbo.GENERO WHERE IdGenero = ?", [id_genero])
    if fila is None:
        raise HTTPException(status_code=404, detail="Género no encontrado.")
    return fila


@router.post("", response_model=GeneroRespuesta, status_code=201, summary="Crear un género")
def crear(genero: GeneroCrear):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.GENERO WHERE IdGenero = ?", [genero.IdGenero]):
        raise HTTPException(status_code=409, detail=f"Ya existe un género con IdGenero {genero.IdGenero}.")
    db.ejecutar(
        "INSERT INTO dbo.GENERO (IdGenero, Nombre) VALUES (?, ?)",
        [genero.IdGenero, genero.Nombre],
    )
    return obtener(genero.IdGenero)


@router.put("/{id_genero}", response_model=GeneroRespuesta, summary="Actualizar un género")
def actualizar(id_genero: int, cambios: GeneroActualizar):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.GENERO WHERE IdGenero = ?", [id_genero]) is None:
        raise HTTPException(status_code=404, detail="Género no encontrado.")
    datos = cambios.model_dump(exclude_unset=True)
    if not datos:
        raise HTTPException(status_code=400, detail="No se envió ningún campo para actualizar.")
    asignaciones = ", ".join(f"{columna} = ?" for columna in datos)
    db.ejecutar(
        f"UPDATE dbo.GENERO SET {asignaciones} WHERE IdGenero = ?",
        [*datos.values(), id_genero],
    )
    return obtener(id_genero)


@router.delete("/{id_genero}", status_code=204, summary="Eliminar un género")
def eliminar(id_genero: int):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.GENERO WHERE IdGenero = ?", [id_genero]) is None:
        raise HTTPException(status_code=404, detail="Género no encontrado.")
    db.ejecutar("DELETE FROM dbo.GENERO WHERE IdGenero = ?", [id_genero])

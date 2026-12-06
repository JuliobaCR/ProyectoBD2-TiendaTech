"""Operaciones CRUD sobre la tabla dbo.PELICULA."""
from fastapi import APIRouter, HTTPException, Query

import db
from schemas import PeliculaActualizar, PeliculaCrear, PeliculaRespuesta

router = APIRouter(prefix="/api/peliculas", tags=["Películas"])

_COLUMNAS = "IdPelicula, RTRIM(Nombre) AS Nombre, Genero, Director, [Año], Calificacion"
# Traduce el nombre del campo Pydantic al nombre real de la columna SQL.
_COLUMNA_SQL = {
    "Nombre": "Nombre",
    "Genero": "Genero",
    "Director": "Director",
    "Anio": "[Año]",
    "Calificacion": "Calificacion",
}


@router.get("", response_model=list[PeliculaRespuesta], summary="Listar películas")
def listar(
    nombre: str | None = Query(None, description="Filtra por nombre (coincidencia parcial)."),
    genero: int | None = Query(None, description="Filtra por IdGenero."),
    director: int | None = Query(None, description="Filtra por IdDirector."),
    anio: int | None = Query(None, alias="Año", description="Filtra por año de estreno."),
):
    sql = f"SELECT {_COLUMNAS} FROM dbo.PELICULA WHERE 1 = 1"
    params: list = []
    if nombre:
        sql += " AND Nombre LIKE ?"
        params.append(f"%{nombre}%")
    if genero is not None:
        sql += " AND Genero = ?"
        params.append(genero)
    if director is not None:
        sql += " AND Director = ?"
        params.append(director)
    if anio is not None:
        sql += " AND [Año] = ?"
        params.append(anio)
    sql += " ORDER BY IdPelicula"
    return db.consultar(sql, params)


@router.get("/{id_pelicula}", response_model=PeliculaRespuesta, summary="Obtener una película")
def obtener(id_pelicula: int):
    fila = db.consultar_uno(f"SELECT {_COLUMNAS} FROM dbo.PELICULA WHERE IdPelicula = ?", [id_pelicula])
    if fila is None:
        raise HTTPException(status_code=404, detail="Película no encontrada.")
    return fila


@router.post("", response_model=PeliculaRespuesta, status_code=201, summary="Crear una película")
def crear(pelicula: PeliculaCrear):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.PELICULA WHERE IdPelicula = ?", [pelicula.IdPelicula]):
        raise HTTPException(status_code=409, detail=f"Ya existe una película con IdPelicula {pelicula.IdPelicula}.")
    db.ejecutar(
        "INSERT INTO dbo.PELICULA (IdPelicula, Nombre, Genero, Director, [Año], Calificacion) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        [pelicula.IdPelicula, pelicula.Nombre, pelicula.Genero, pelicula.Director,
         pelicula.Anio, pelicula.Calificacion],
    )
    return obtener(pelicula.IdPelicula)


@router.put("/{id_pelicula}", response_model=PeliculaRespuesta, summary="Actualizar una película")
def actualizar(id_pelicula: int, cambios: PeliculaActualizar):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.PELICULA WHERE IdPelicula = ?", [id_pelicula]) is None:
        raise HTTPException(status_code=404, detail="Película no encontrada.")
    datos = cambios.model_dump(exclude_unset=True)
    if not datos:
        raise HTTPException(status_code=400, detail="No se envió ningún campo para actualizar.")
    asignaciones = ", ".join(f"{_COLUMNA_SQL[campo]} = ?" for campo in datos)
    db.ejecutar(
        f"UPDATE dbo.PELICULA SET {asignaciones} WHERE IdPelicula = ?",
        [*datos.values(), id_pelicula],
    )
    return obtener(id_pelicula)


@router.delete("/{id_pelicula}", status_code=204, summary="Eliminar una película")
def eliminar(id_pelicula: int):
    if db.consultar_uno("SELECT 1 AS x FROM dbo.PELICULA WHERE IdPelicula = ?", [id_pelicula]) is None:
        raise HTTPException(status_code=404, detail="Película no encontrada.")
    db.ejecutar("DELETE FROM dbo.PELICULA WHERE IdPelicula = ?", [id_pelicula])

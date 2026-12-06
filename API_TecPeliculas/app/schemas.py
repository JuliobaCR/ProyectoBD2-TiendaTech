"""Esquemas de entrada/salida de la API.

Los nombres de los campos coinciden con las columnas reales de la base de datos
TEC_PELICULAS para mantener la trazabilidad con el esquema SQL.
"""
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# ACTOR
# ---------------------------------------------------------------------------
class ActorCrear(BaseModel):
    IdActor: int = Field(..., description="Identificador del actor.")
    Nombre: str | None = Field(None, max_length=50)
    Pais: str | None = Field(None, max_length=50)
    Nacimiento: int | None = Field(None, description="Año de nacimiento.")


class ActorActualizar(BaseModel):
    Nombre: str | None = Field(None, max_length=50)
    Pais: str | None = Field(None, max_length=50)
    Nacimiento: int | None = None


class ActorRespuesta(BaseModel):
    IdActor: int
    Nombre: str | None = None
    Pais: str | None = None
    Nacimiento: int | None = None


# ---------------------------------------------------------------------------
# DIRECTOR
# ---------------------------------------------------------------------------
class DirectorCrear(BaseModel):
    IdDirector: int
    Nombre: str | None = Field(None, max_length=50)
    Pais: str | None = Field(None, max_length=50)


class DirectorActualizar(BaseModel):
    Nombre: str | None = Field(None, max_length=50)
    Pais: str | None = Field(None, max_length=50)


class DirectorRespuesta(BaseModel):
    IdDirector: int
    Nombre: str | None = None
    Pais: str | None = None


# ---------------------------------------------------------------------------
# GENERO
# ---------------------------------------------------------------------------
class GeneroCrear(BaseModel):
    IdGenero: int
    Nombre: str = Field(..., max_length=50)


class GeneroActualizar(BaseModel):
    Nombre: str | None = Field(None, max_length=50)


class GeneroRespuesta(BaseModel):
    IdGenero: int
    Nombre: str


# ---------------------------------------------------------------------------
# PELICULA
# ---------------------------------------------------------------------------
class PeliculaCrear(BaseModel):
    IdPelicula: int
    Nombre: str | None = Field(None, max_length=50)
    Genero: int | None = Field(None, description="IdGenero de la película.")
    Director: int | None = Field(None, description="IdDirector de la película.")
    Anio: int | None = Field(None, alias="Año", description="Año de estreno.")
    Calificacion: int | None = None

    model_config = {"populate_by_name": True}


class PeliculaActualizar(BaseModel):
    Nombre: str | None = Field(None, max_length=50)
    Genero: int | None = None
    Director: int | None = None
    Anio: int | None = Field(None, alias="Año")
    Calificacion: int | None = None

    model_config = {"populate_by_name": True}


class PeliculaRespuesta(BaseModel):
    IdPelicula: int
    Nombre: str | None = None
    Genero: int | None = None
    Director: int | None = None
    Año: int | None = None
    Calificacion: int | None = None


# ---------------------------------------------------------------------------
# REPARTO
# ---------------------------------------------------------------------------
class RepartoCrear(BaseModel):
    IdPelicula: int
    IdActor: int
    Personaje: str | None = Field(None, max_length=50)
    Calificacion: int | None = None


class RepartoActualizar(BaseModel):
    Personaje: str | None = Field(None, max_length=50)
    Calificacion: int | None = None


class RepartoRespuesta(BaseModel):
    IdPelicula: int
    IdActor: int
    Personaje: str | None = None
    Calificacion: int | None = None

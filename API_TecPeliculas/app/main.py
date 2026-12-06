"""Punto de entrada de la API TEC_PELICULAS (FastAPI).
Primera vez:
desde la carpeta

pip install -r requirements.txt

.\iniciar_api.bat

Ejecutar desde la carpeta app/:
    python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

Documentación interactiva en http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

import db
from routers import actores, directores, generos, peliculas, reparto, reportes

app = FastAPI(
    title="API TEC_PELICULAS",
    version="1.0.0",
    description=(
        "API REST (FastAPI) para la base de datos TEC_PELICULAS en SQL Server. "
        "Expone CRUD de ACTOR, DIRECTOR, GENERO, PELICULA y REPARTO, además de "
        "endpoints de reportes basados en las consultas avanzadas."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(db.ErrorBD)
async def error_bd_handler(_request: Request, exc: db.ErrorBD) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.get("/", tags=["Sistema"], summary="Raíz")
def raiz():
    return {"api": "TEC_PELICULAS", "documentacion": "/docs"}


@app.get("/api/salud", tags=["Sistema"], summary="Verificar conexión a la base de datos")
def salud():
    db.consultar("SELECT 1 AS ok")
    return {"estado": "ok", "base": "TEC_PELICULAS"}


app.include_router(actores.router)
app.include_router(directores.router)
app.include_router(generos.router)
app.include_router(peliculas.router)
app.include_router(reparto.router)
app.include_router(reportes.router)

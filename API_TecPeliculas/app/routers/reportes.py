"""Reportes de solo lectura.

Cada endpoint corresponde a una de las 10 consultas avanzadas de
TEC_PELICULAS_10_ejercicios_avanzados.sql, más un par de reportes de apoyo.
Todas las consultas son parametrizadas y no modifican datos.
"""
from fastapi import APIRouter

import db

router = APIRouter(prefix="/api/reportes", tags=["Reportes"])


@router.get("/peliculas-sobre-promedio-genero", summary="Ejercicio 1: películas sobre el promedio de su género")
def peliculas_sobre_promedio_genero():
    return db.consultar(
        """
        SELECT G.Nombre AS Genero,
               P.Nombre AS Pelicula,
               P.Calificacion,
               PROM.Promedio AS PromedioGenero,
               P.Calificacion - PROM.Promedio AS Diferencia
        FROM PELICULA P
        INNER JOIN GENERO G ON P.Genero = G.IdGenero
        INNER JOIN (
            SELECT Genero, AVG(Calificacion * 1.0) AS Promedio
            FROM PELICULA
            WHERE Genero IS NOT NULL
            GROUP BY Genero
        ) PROM ON PROM.Genero = P.Genero
        WHERE P.Calificacion > PROM.Promedio
        ORDER BY Diferencia DESC;
        """
    )


@router.get("/directores-sobre-promedio", summary="Ejercicio 2: directores sobre el promedio de producción")
def directores_sobre_promedio():
    return db.consultar(
        """
        WITH Conteo AS (
            SELECT D.IdDirector, D.Nombre, D.Pais, COUNT(P.IdPelicula) AS Cantidad
            FROM DIRECTOR D
            LEFT JOIN PELICULA P ON P.Director = D.IdDirector
            GROUP BY D.IdDirector, D.Nombre, D.Pais
        )
        SELECT C.IdDirector, C.Nombre, C.Pais,
               C.Cantidad AS CantidadPeliculas,
               (SELECT AVG(Cantidad * 1.0) FROM Conteo) AS PromedioGeneral
        FROM Conteo C
        WHERE C.Cantidad > (SELECT AVG(Cantidad * 1.0) FROM Conteo)
        ORDER BY C.Cantidad DESC;
        """
    )


@router.get("/actores-varios-generos", summary="Ejercicio 3: actores que participaron en varios géneros")
def actores_varios_generos():
    return db.consultar(
        """
        SELECT A.IdActor, A.Nombre, A.Pais,
               COUNT(DISTINCT P.IdPelicula) AS CantidadPeliculas,
               COUNT(DISTINCT P.Genero) AS CantidadGeneros,
               AVG(R.Calificacion * 1.0) AS PromedioInterpretacion
        FROM ACTOR A
        INNER JOIN REPARTO R ON R.IdActor = A.IdActor
        INNER JOIN PELICULA P ON P.IdPelicula = R.IdPelicula
        GROUP BY A.IdActor, A.Nombre, A.Pais
        HAVING COUNT(DISTINCT P.Genero) >= 2
        ORDER BY CantidadGeneros DESC, PromedioInterpretacion DESC;
        """
    )


@router.get("/mejor-pelicula-por-genero", summary="Ejercicio 4: mejor película de cada género")
def mejor_pelicula_por_genero():
    return db.consultar(
        """
        SELECT Genero, Pelicula, Año, Calificacion, Posicion
        FROM (
            SELECT G.Nombre AS Genero,
                   P.Nombre AS Pelicula,
                   P.[Año] AS Año,
                   P.Calificacion,
                   DENSE_RANK() OVER (PARTITION BY P.Genero ORDER BY P.Calificacion DESC) AS Posicion
            FROM PELICULA P
            INNER JOIN GENERO G ON P.Genero = G.IdGenero
        ) T
        WHERE Posicion = 1
        ORDER BY Genero, Pelicula;
        """
    )


@router.get("/coincidencias-huerfanos", summary="Ejercicio 5: coincidencias y datos sin correspondencia")
def coincidencias_huerfanos():
    return db.consultar(
        """
        SELECT
            CASE
                WHEN P.IdPelicula IS NOT NULL AND G.IdGenero IS NOT NULL AND D.IdDirector IS NOT NULL
                     THEN 'Película válida'
                WHEN P.IdPelicula IS NOT NULL AND G.IdGenero IS NULL AND D.IdDirector IS NULL
                     THEN 'Película sin género ni director válidos'
                WHEN P.IdPelicula IS NOT NULL AND G.IdGenero IS NULL
                     THEN 'Película sin género válido'
                WHEN P.IdPelicula IS NOT NULL AND D.IdDirector IS NULL
                     THEN 'Película sin director válido'
                WHEN G.IdGenero IS NOT NULL AND P.IdPelicula IS NULL
                     THEN 'Género sin películas'
                WHEN D.IdDirector IS NOT NULL AND P.IdPelicula IS NULL
                     THEN 'Director sin películas'
                ELSE 'Otro'
            END AS Estado,
            P.IdPelicula, P.Nombre AS Pelicula,
            G.IdGenero, G.Nombre AS Genero,
            D.IdDirector, D.Nombre AS Director
        FROM PELICULA P
        FULL OUTER JOIN GENERO G ON P.Genero = G.IdGenero
        FULL OUTER JOIN DIRECTOR D ON P.Director = D.IdDirector
        ORDER BY Estado;
        """
    )


@router.get("/cronologia-directores", summary="Ejercicio 6: diferencia de años entre películas de un director")
def cronologia_directores():
    return db.consultar(
        """
        SELECT D.Nombre AS Director,
               P.Nombre AS Pelicula,
               P.[Año] AS Año,
               LAG(P.Nombre) OVER (PARTITION BY P.Director ORDER BY P.[Año], P.IdPelicula) AS PeliculaAnterior,
               LAG(P.[Año]) OVER (PARTITION BY P.Director ORDER BY P.[Año], P.IdPelicula) AS AñoAnterior,
               P.[Año] - LAG(P.[Año]) OVER (PARTITION BY P.Director ORDER BY P.[Año], P.IdPelicula) AS AñosTranscurridos
        FROM PELICULA P
        INNER JOIN DIRECTOR D ON P.Director = D.IdDirector
        ORDER BY D.Nombre, P.[Año], P.IdPelicula;
        """
    )


@router.get("/parejas-actores", summary="Ejercicio 7: parejas de actores que trabajaron juntos")
def parejas_actores():
    return db.consultar(
        """
        WITH Promedios AS (
            SELECT IdActor, AVG(Calificacion * 1.0) AS Promedio
            FROM REPARTO
            GROUP BY IdActor
        )
        SELECT A1.Nombre AS Actor1, A2.Nombre AS Actor2,
               COUNT(DISTINCT R1.IdPelicula) AS PeliculasCompartidas,
               P1.Promedio AS PromedioActor1,
               P2.Promedio AS PromedioActor2
        FROM REPARTO R1
        INNER JOIN REPARTO R2 ON R1.IdPelicula = R2.IdPelicula AND R1.IdActor < R2.IdActor
        INNER JOIN ACTOR A1 ON A1.IdActor = R1.IdActor
        INNER JOIN ACTOR A2 ON A2.IdActor = R2.IdActor
        LEFT JOIN Promedios P1 ON P1.IdActor = R1.IdActor
        LEFT JOIN Promedios P2 ON P2.IdActor = R2.IdActor
        GROUP BY A1.Nombre, A2.Nombre, P1.Promedio, P2.Promedio
        ORDER BY PeliculasCompartidas DESC, Actor1, Actor2;
        """
    )


@router.get("/participacion-generos", summary="Ejercicio 8: participación de cada género en el catálogo")
def participacion_generos():
    return db.consultar(
        """
        WITH Total AS (
            SELECT COUNT(*) AS Cantidad
            FROM PELICULA P
            INNER JOIN GENERO G ON P.Genero = G.IdGenero
        )
        SELECT G.IdGenero, G.Nombre AS Genero,
               COUNT(P.IdPelicula) AS CantidadPeliculas,
               T.Cantidad AS TotalPeliculasConGenero,
               ROUND(COUNT(P.IdPelicula) * 100.0 / NULLIF(T.Cantidad, 0), 2) AS PorcentajeParticipacion,
               RANK() OVER (ORDER BY COUNT(P.IdPelicula) DESC) AS Posicion
        FROM GENERO G
        LEFT JOIN PELICULA P ON P.Genero = G.IdGenero
        CROSS JOIN Total T
        GROUP BY G.IdGenero, G.Nombre, T.Cantidad
        ORDER BY CantidadPeliculas DESC;
        """
    )


@router.get("/peliculas-reparto-sobre-promedio", summary="Ejercicio 9: películas con reparto sobre el promedio general")
def peliculas_reparto_sobre_promedio():
    return db.consultar(
        """
        SELECT P.Nombre AS Pelicula,
               COUNT(DISTINCT R.IdActor) AS CantidadActores,
               MIN(R.Calificacion) AS CalificacionMinima,
               MAX(R.Calificacion) AS CalificacionMaxima,
               AVG(R.Calificacion * 1.0) AS PromedioReparto,
               (SELECT AVG(Calificacion * 1.0) FROM REPARTO) AS PromedioGeneral,
               AVG(R.Calificacion * 1.0) - (SELECT AVG(Calificacion * 1.0) FROM REPARTO) AS Diferencia
        FROM PELICULA P
        LEFT JOIN REPARTO R ON R.IdPelicula = P.IdPelicula
        GROUP BY P.Nombre
        HAVING AVG(R.Calificacion * 1.0) > (SELECT AVG(Calificacion * 1.0) FROM REPARTO)
        ORDER BY PromedioReparto DESC;
        """
    )


@router.get("/actores-en-todas-las-peliculas", summary="Ejercicio 10: actores presentes en todas las películas de un director")
def actores_en_todas_las_peliculas():
    return db.consultar(
        """
        SELECT D.Nombre AS Director,
               (SELECT COUNT(*) FROM PELICULA P2 WHERE P2.Director = D.IdDirector) AS TotalPeliculasDirector,
               A.Nombre AS Actor,
               COUNT(DISTINCT P.IdPelicula) AS PeliculasParticipadas,
               AVG(R.Calificacion * 1.0) AS PromedioInterpretacion
        FROM DIRECTOR D
        INNER JOIN PELICULA P ON P.Director = D.IdDirector
        INNER JOIN REPARTO R ON R.IdPelicula = P.IdPelicula
        INNER JOIN ACTOR A ON A.IdActor = R.IdActor
        GROUP BY D.IdDirector, D.Nombre, A.IdActor, A.Nombre
        HAVING COUNT(DISTINCT P.IdPelicula) = (SELECT COUNT(*) FROM PELICULA P2 WHERE P2.Director = D.IdDirector)
        ORDER BY D.Nombre, A.Nombre;
        """
    )


@router.get("/calificaciones-por-genero", summary="Apoyo: distribución de calificaciones por género")
def calificaciones_por_genero():
    return db.consultar(
        """
        SELECT G.Nombre AS Genero,
               SUM(CASE WHEN P.Calificacion = 10 THEN 1 ELSE 0 END) AS Excelente,
               SUM(CASE WHEN P.Calificacion BETWEEN 7 AND 9 THEN 1 ELSE 0 END) AS Regular,
               SUM(CASE WHEN P.Calificacion < 7 THEN 1 ELSE 0 END) AS Mala
        FROM GENERO G
        LEFT JOIN PELICULA P ON P.Genero = G.IdGenero
        GROUP BY G.Nombre
        ORDER BY G.Nombre;
        """
    )


@router.get("/rango-calificacion", summary="Apoyo: rango cualitativo de cada película")
def rango_calificacion():
    return db.consultar(
        """
        SELECT P.Nombre AS Pelicula,
               CASE
                   WHEN P.Calificacion BETWEEN 9 AND 10 THEN 'Excelente'
                   WHEN P.Calificacion BETWEEN 6 AND 8 THEN 'Buena'
                   WHEN P.Calificacion BETWEEN 4 AND 5 THEN 'Regular'
                   ELSE 'Mala'
               END AS Rango,
               P.Calificacion
        FROM PELICULA P
        ORDER BY P.Calificacion DESC, P.Nombre;
        """
    )

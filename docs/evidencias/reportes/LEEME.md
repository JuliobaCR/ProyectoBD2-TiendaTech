# Evidencias de los reportes (Compañera 2)

Rama: `evidencias-reportes`. Los pasos para subir están en `docs/TAREAS_EQUIPO.md`.

Ingresar a la aplicación como administrador (usuario en el `README.md`) e ir a
**Administración → Reportes**.

## Archivos que hay que agregar a esta carpeta

| Archivo | Cómo se obtiene |
|---|---|
| `R01.png` … `R10.png` | Una captura de cada reporte en la aplicación, del R1 al R10 (diez archivos). |
| `R04_ssms.png` | En SSMS, sobre la base `TiendaTechDB`, ejecutar `EXEC dbo.usp_Reporte_R4_EvolucionMensual @Anio = 2026;` con los mismos filtros que en la aplicación y capturar el resultado. Sirve para mostrar que la aplicación y SQL Server dan lo mismo. |
| `R02_ssms.png` | Lo mismo con `EXEC dbo.usp_Reporte_R2_MatrizClienteCategoria;` (es el reporte con PIVOT). |
| `R04.csv` y `R06.csv` | En la aplicación, abrir esos reportes y usar el botón de exportar a CSV. Guardar aquí los dos archivos descargados. |

Si un procedimiento pide parámetros, se ven en `sql/06_reportes.sql`.

## Observaciones

Integrante: Nahomy Gomez

Fecha en que se ejecutó: 01/12/2026

Una línea por reporte explicando qué responde y qué técnica de SQL usa (HAVING,
subconsulta, PIVOT, RANK, LAG…). La técnica está en el comentario de cada
procedimiento en `sql/06_reportes.sql`:

- R1: Top de clientes por monto comprado (monto, cantidad de pedidos y productos
  distintos). Usa **HAVING** para exigir un mínimo de pedidos y `ROW_NUMBER()` para
  numerar el ranking.
- R2: Matriz cliente × categoría con el total comprado por cliente en cada categoría.
  Usa **PIVOT** con SQL dinámico cuyas columnas salen de la tabla `Categoria` (pasan
  por `QUOTENAME`, sin concatenar entrada del usuario).
- R3: Ventas por marca y por mes del año elegido, en formato matricial. Usa
  **agregación condicional** (`SUM(CASE WHEN Mes = n …)`) y un `LEFT JOIN` para que los
  meses sin venta aparezcan en 0 y no se pierdan las marcas sin ventas.
- R4: Evolución mensual con ventas, cantidad de pedidos y ticket promedio. Usa un
  **calendario de 12 meses con `LEFT JOIN`** para mostrar también los meses sin ventas.
- R5: Productos más vendidos (top 10) por unidades o por ingresos, con categoría y
  marca. Usa **`RANK()`** (función de ventana) para dar la posición en ambos criterios.
- R6: Inventario crítico: productos bajo el mínimo, faltante, unidades a reponer y
  costo estimado de reposición, con los días de cobertura según la venta diaria. Usa
  un `LEFT JOIN` con las ventas del período.
- R7: Rentabilidad por producto o por categoría: ingresos, costo histórico, utilidad
  bruta y margen. Distingue **utilidad ≠ ventas** y agrupa con `SUM`.
- R8: Clientes que nunca han comprado o que no compraron en el rango de fechas. Usa
  **`NOT EXISTS`** (subconsulta correlacionada) y `OUTER APPLY` para la última compra.
- R9: Comparación temporal de ventas mes contra mes, con variación absoluta y
  porcentual. Usa **`LAG()`** (función de ventana) para tomar el mes anterior.
- R10: Resumen operativo de pedidos con filtros por estado, cliente, fechas y texto.
  Es un listado que **incluye los pedidos cancelados** (no es un reporte de ventas).

# Evidencias de pruebas, concurrencia e índices (Compañera 1)

Rama: `evidencias-pruebas`. Los pasos para subir están en `docs/TAREAS_EQUIPO.md`.

## Archivos que hay que agregar a esta carpeta

| Archivo | Cómo se obtiene |
|---|---|
| `01_pruebas_resultado.png` | Abrir `sql/07_pruebas.sql` en SSMS, presionar F5 y capturar la tabla final: deben salir 20 pruebas en PASA. |
| `02_pruebas_mensajes.png` | En esa misma ejecución, capturar la pestaña **Messages**. |
| `03_sobreventa.png` | Captura de la fila de la prueba de sobreventa (el checkout se rechaza y el inventario no cambia). |
| `04_concurrencia.png` | En una consola, dentro de la carpeta del proyecto, ejecutar `.venv\Scripts\python pruebas\prueba_concurrencia.py` y capturar la salida: de dos compras simultáneas de la última unidad, solo una se confirma. |
| `05_indices_lecturas.png` | Abrir `sql/09_evidencia_indices.sql` en SSMS, activar **Include Actual Execution Plan** (Ctrl+M), presionar F5 y capturar **Messages** con las lecturas lógicas antes y después del índice. |
| `06_indices_plan.png` | En esa misma ejecución, capturar un plan donde aparezca **Index Seek**. |

Después de `07_pruebas.sql` conviene volver a ejecutar `instalar_bd.bat` para dejar la
base limpia. `09_evidencia_indices.sql` no deja cambios (termina con ROLLBACK).

## Observaciones

Integrante: Daniela Gonzalez Vargas

Fecha en que se ejecutó: 04/12/26

Una línea por captura explicando qué demuestra:

- `01_pruebas_resultado.png`: Se ejecutó el archivo de pruebas en SQL Server y se comprobó que las 20 pruebas se completaron correctamente, con el resultado PASA y sin ningún fallo.

- `02_pruebas_mensajes.png`: Se muestran los mensajes generados durante la ejecución de las pruebas, los cuales permiten revisar el proceso y comprobar que el script terminó de ejecutarse.

- `03_sobreventa.png`: Se comprobó que el sistema rechaza una compra cuando no hay suficientes existencias. El pedido no se registra y el inventario se mantiene sin cambios.

- `04_concurrencia.png`: Se realizaron dos compras simultáneas de un producto que tenía una sola unidad disponible. Una compra fue confirmada y la otra rechazada, evitando que el inventario quedara negativo.

- `05_indices_lecturas.png`: Se compararon las lecturas lógicas antes y después de utilizar los índices. Los resultados muestran una disminución en las lecturas, lo que demuestra que las consultas pueden realizarse de manera más eficiente.

- `06_indices_plan.png`: Se muestra un plan de ejecución donde aparece la operación Index Seek utilizando el índice IX_Pedido_Cliente_Fecha. Esto demuestra que SQL Server utiliza el índice para localizar los pedidos de un cliente.

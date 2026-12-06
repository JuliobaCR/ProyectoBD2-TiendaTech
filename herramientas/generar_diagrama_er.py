"""Genera el diagrama entidad-relación completo (las 25 tablas con todas sus columnas).

Lee la estructura real desde el catálogo de SQL Server (no está escrita a mano), así
que siempre coincide con la base instalada. Produce:

    docs/Diagrama_ER_completo.html   (se abre en el navegador; se puede hacer zoom)
    docs/Diagrama_ER_completo.png    (imagen para el documento o la presentación)

Uso (desde la raíz del proyecto, con SQL Server encendido y la base instalada):
    .venv\\Scripts\\python herramientas\\generar_diagrama_er.py
"""
import html
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SERVIDOR = r"localhost\SQLEXPRESS"
BASE = "TiendaTechDB"
SEP = "\x1f"

CONSULTA_COLUMNAS = f"""
SET NOCOUNT ON;
SELECT t.name, c.name, ty.name,
       CASE WHEN ty.name IN ('nvarchar','varchar','nchar','char')
            THEN CASE WHEN c.max_length = -1 THEN 'max'
                      WHEN ty.name LIKE 'n%' THEN CAST(c.max_length/2 AS varchar(10))
                      ELSE CAST(c.max_length AS varchar(10)) END
            WHEN ty.name = 'decimal' THEN CAST(c.precision AS varchar(5)) + '-' + CAST(c.scale AS varchar(5))
            ELSE '' END,
       c.is_nullable,
       CASE WHEN EXISTS (SELECT 1 FROM sys.index_columns ic JOIN sys.indexes i ON i.object_id = ic.object_id AND i.index_id = ic.index_id
                         WHERE i.is_primary_key = 1 AND ic.object_id = c.object_id AND ic.column_id = c.column_id) THEN 1 ELSE 0 END,
       CASE WHEN EXISTS (SELECT 1 FROM sys.foreign_key_columns f WHERE f.parent_object_id = c.object_id AND f.parent_column_id = c.column_id) THEN 1 ELSE 0 END,
       CASE WHEN EXISTS (SELECT 1 FROM sys.index_columns ic JOIN sys.indexes i ON i.object_id = ic.object_id AND i.index_id = ic.index_id
                         WHERE i.is_unique_constraint = 1 AND ic.object_id = c.object_id AND ic.column_id = c.column_id) THEN 1 ELSE 0 END,
       c.is_computed
FROM sys.tables t JOIN sys.columns c ON c.object_id = t.object_id JOIN sys.types ty ON ty.user_type_id = c.user_type_id
WHERE t.is_ms_shipped = 0
ORDER BY t.name, c.column_id;
"""

CONSULTA_RELACIONES = """
SET NOCOUNT ON;
SELECT OBJECT_NAME(f.referenced_object_id), OBJECT_NAME(f.parent_object_id),
       STRING_AGG(pc.name, ', '), MAX(CAST(pc.is_nullable AS int))
FROM sys.foreign_keys f
JOIN sys.foreign_key_columns fc ON fc.constraint_object_id = f.object_id
JOIN sys.columns pc ON pc.object_id = fc.parent_object_id AND pc.column_id = fc.parent_column_id
GROUP BY f.object_id, f.referenced_object_id, f.parent_object_id
ORDER BY 1, 2;
"""


def consultar(sql: str) -> list[list[str]]:
    salida = subprocess.run(["sqlcmd", "-S", SERVIDOR, "-d", BASE, "-E", "-C", "-l", "30", "-h", "-1", "-W",
                             "-s", SEP, "-f", "65001", "-Q", sql],
                            capture_output=True, check=True).stdout.decode("utf-8")
    return [linea.split(SEP) for linea in salida.splitlines() if SEP in linea]


def mermaid() -> str:
    lineas = ["erDiagram"]
    tablas: dict[str, list[str]] = {}
    for tabla, col, tipo, largo, nulo, pk, fk, uk, calc in consultar(CONSULTA_COLUMNAS):
        tipo_txt = f"{tipo}({largo})" if largo else tipo
        claves = ", ".join(k for k, v in (("PK", pk), ("FK", fk), ("UK", uk)) if v == "1")
        nota = "calculada" if calc == "1" else ("opcional" if nulo == "1" and pk != "1" else "")
        attr = f"        {tipo_txt} {col}"
        if claves:
            attr += f" {claves}"
        if nota:
            attr += f' "{nota}"'
        tablas.setdefault(tabla, []).append(attr)
    for tabla, attrs in tablas.items():
        lineas += [f"    {tabla} {{", *attrs, "    }"]
    for padre, hija, columnas, nula in consultar(CONSULTA_RELACIONES):
        izquierda = "|o" if nula == "1" else "||"
        lineas.append(f'    {padre} {izquierda}--o{{ {hija} : "{columnas}"')
    return "\n".join(lineas), len(tablas)


PAGINA = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>TiendaTech · Diagrama ER completo</title>
<style>
  body {{ margin: 0; background: #fff; font-family: "Segoe UI", Arial, sans-serif; color: #0d1321; }}
  header {{ padding: 18px 28px 6px; }}
  h1 {{ margin: 0; font-size: 22px; }}
  p {{ margin: 4px 0 0; color: #555; font-size: 13px; }}
  #diagrama {{ padding: 10px 20px 24px; }}
</style></head>
<body>
<header><h1>TiendaTech · Diagrama entidad-relación ({tablas} tablas)</h1>
<p>Generado desde el catálogo de SQL Server (base {base}). PK = llave primaria, FK = llave foránea, UK = única.
Cada línea va de la tabla padre a la hija y lleva el nombre de la columna foránea.</p></header>
<div id="diagrama"></div>
<pre id="fuente" hidden>{fuente}</pre>
<script type="module">
  import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.esm.min.mjs";
  mermaid.initialize({{ startOnLoad: false, theme: "default", er: {{ useMaxWidth: false, layoutDirection: "LR" }} }});
  const {{ svg }} = await mermaid.render("er-completo", document.getElementById("fuente").textContent);
  document.getElementById("diagrama").innerHTML = svg;
  const r = document.querySelector("#diagrama svg").getBoundingClientRect();
  document.title = "LISTO " + Math.ceil(r.width + 40) + "x" + Math.ceil(r.bottom + 30);
</script>
</body></html>
"""


def buscar_chrome() -> str | None:
    for ruta in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                 r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                 r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                 r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"):
        if Path(ruta).exists():
            return ruta
    return shutil.which("chrome") or shutil.which("msedge")


def main() -> None:
    fuente, n = mermaid()
    archivo_html = RAIZ / "docs" / "Diagrama_ER_completo.html"
    archivo_html.write_text(PAGINA.format(tablas=n, base=BASE, fuente=html.escape(fuente)), encoding="utf-8")
    print("HTML:", archivo_html)

    navegador = buscar_chrome()
    if not navegador:
        print("No se encontró Chrome ni Edge: abra el HTML y haga una captura.")
        return
    archivo_png = RAIZ / "docs" / "Diagrama_ER_completo.png"
    with tempfile.TemporaryDirectory() as perfil:
        base = [navegador, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={perfil}",
                "--virtual-time-budget=60000"]
        dom = subprocess.run(base + ["--dump-dom", archivo_html.as_uri()], capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
        medida = re.search(r"<title>LISTO (\d+)x(\d+)</title>", dom)
        ancho, alto = (int(medida.group(1)), int(medida.group(2))) if medida else (4000, 3000)
        subprocess.run(base + [f"--window-size={ancho},{alto}", "--force-device-scale-factor=1.5",
                               f"--screenshot={archivo_png}", archivo_html.as_uri()],
                       capture_output=True, timeout=120)
    print("PNG:", archivo_png if archivo_png.exists() else "no se pudo generar", f"({ancho}x{alto})")
    print(json.dumps({"tablas": n}))


if __name__ == "__main__":
    main()

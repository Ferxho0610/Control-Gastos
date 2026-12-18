<!-- BORRADOR: reescríbelo con tus propias palabras y borra este aviso. Completa el video, tu GitHub y tu edX.
     Antes de entregar, ejecuta las pruebas tú mismo (ver abajo) para que lo que afirmas sea cierto. -->

# Control de gastos personales

**Video de demostración:** PEGA_AQUI_EL_ENLACE_DE_YOUTUBE
**Autor:** Henry Adrian Flores Heredia, Santa Cruz, Bolivia (UTEPSA, Ingeniería de Sistemas)
**GitHub:** TU_USUARIO_DE_GITHUB | **edX:** TU_USUARIO_DE_EDX

## Descripción

Control de gastos personales es una aplicación web para registrar ingresos y gastos en bolivianos, fijar un presupuesto mensual por categoría y ver en qué se va el dinero. Cada persona crea su cuenta y solo ve sus propios datos. Está hecha en **Python** con Streamlit, guarda los datos en **SQL** (SQLite) y usa algoritmos y estructuras de datos escritos a mano para analizar los movimientos.

Elegí este proyecto porque es un problema real: muchas personas, yo incluido, no saben cuánto gastan al mes ni en qué. Además quise que reuniera lo aprendido en las semanas 0 a 7 del curso, así que cada parte usa una herramienta distinta del temario.

## Qué hace cada archivo

- `app.py`: la interfaz. Tiene la pantalla de acceso y un panel con cinco pestañas: nuevo movimiento, historial (editar, eliminar, deshacer y exportar a Excel o TXT), presupuestos con alertas, gráficos y análisis.
- `src/database.py`: crea las tablas `usuarios`, `movimientos` y `presupuestos`, un índice por usuario y fecha, y la función `conectar`, que confirma los cambios o los deshace si hay un error.
- `src/auth.py`: registro e inicio de sesión. Las contraseñas se guardan como huella PBKDF2-SHA256 con sal aleatoria.
- `src/transacciones.py`: alta, edición, borrado y consulta de movimientos y presupuestos, y los totales del mes con `SUM` y `GROUP BY`.
- `src/reportes.py`: resumen, alertas de presupuesto y exportación a Excel, TXT y CSV.
- `src/algoritmos.py`: búsqueda lineal y binaria, ordenamiento por selección y merge sort, todos escritos a mano.
- `src/estructuras.py`: lista enlazada, tabla hash con encadenamiento y pila.
- `src/analisis.py`: lee el CSV, suma los gastos por categoría, ordena, busca y genera el reporte.
- `analizar.py`: el mismo análisis desde la terminal, con argumentos de línea de comandos. También mide la velocidad de los algoritmos con `--benchmark`.
- `datos/ejemplo.csv`: datos de muestra para probarlo.
- `tests/test_app.py`: 53 pruebas automáticas, que GitHub Actions ejecuta en cada cambio (`.github/workflows/tests.yml`).

## Relación con el curso

Decidí hacer todo el proyecto en Python, así que de las semanas dedicadas a C aplico los conceptos que existen en Python y lo explico con honestidad.

- **Semana 0 (pensamiento computacional):** el dinero se representa como enteros en centavos y las alertas de presupuesto siguen este pseudocódigo:

  ```
  para cada presupuesto:
      gastado = suma de los gastos de esa categoría en el mes
      si gastado > límite:        alerta = "excedido"
      si no, si gastado >= 80 %:  alerta = "cerca"
      si no:                      alerta = "ok"
  ```
- **Semana 1:** tipos, variables, operadores, condicionales y bucles. Los decimales de computador son imprecisos (`0.1 + 0.2` da `0.30000000000000004`), y por eso uso centavos enteros y convierto "85.50" a 8550 a mano, sin `float`.
- **Semana 2:** listas y cadenas de texto, argumentos de la línea de comandos leídos a mano de `sys.argv`, y criptografía: contraseñas con PBKDF2 y huella SHA-256 de los archivos.
- **Semana 3:** merge sort recursivo (O(n log n)), ordenamiento por selección (O(n²)), búsqueda lineal y búsqueda binaria (O(log n)). Con `python analizar.py --benchmark 2000` se ve la diferencia de velocidad.
- **Semana 4:** lectura de archivos CSV, hexadecimal (la huella SHA-256) y referencias entre nodos. Python no tiene punteros ni `malloc`: administra la memoria solo, así que esa parte del tema solo la aplico de forma indirecta.
- **Semana 5:** una lista enlazada, una tabla hash con encadenamiento (suma los gastos por categoría) y una pila (deshacer la última eliminación). No usé colas, árboles ni tries porque el proyecto no los necesitaba.
- **Semana 6:** toda la aplicación, con funciones, módulos y pandas.
- **Semana 7:** tres tablas con restricciones (`UNIQUE`, `CHECK`, claves foráneas), consultas parametrizadas contra la inyección SQL, un índice, funciones de agregación y transacciones.

## Decisiones de diseño

- **Centavos enteros:** la base guarda los montos como enteros porque los decimales acumulan errores de redondeo.
- **Fecha como texto AAAA-MM-DD:** se ordena bien alfabéticamente y permite filtrar un mes con un rango (`BETWEEN`), que además aprovecha el índice.
- **Algoritmos propios en vez de `sorted()`:** el objetivo era aprender cómo funcionan. Uso selección para las categorías (pocas) y merge sort para los movimientos (muchos), y las pruebas comprueban que dan el mismo resultado que `sorted()`.
- **Una pila para deshacer:** el último movimiento eliminado es el primero que se puede recuperar.
- **Seguridad:** consultas parametrizadas, filtro por `usuario_id` en cada consulta, comparación de contraseñas en tiempo constante y descripciones saneadas en el CSV y en el Excel para evitar fórmulas.

## Cómo ejecutarlo

```
pip install -r requirements.txt
streamlit run app.py
python analizar.py datos/ejemplo.csv --mes 2026-12 --buscar 60
python analizar.py --benchmark 2000
pytest
```

## Uso de inteligencia artificial

Usé Claude (Anthropic), como permiten las reglas del proyecto final de CS50, para ayudar a desarrollar y revisar el código. Esto también está indicado en los comentarios al inicio de cada archivo de código. Revisé y probé el proyecto, y puedo explicar cada parte.

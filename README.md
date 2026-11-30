# SmartHome · CommandFlow

Aplicación web que simula una casa inteligente controlada por **instrucciones escritas**.
El usuario escribe comandos como `ENCENDER luz_sala` en una consola y el sistema los
procesa como un compilador: análisis léxico, sintáctico y semántico, código intermedio,
optimización y ejecución en una máquina virtual propia.

Proyecto integrador de **Lenguajes y Autómatas I y II**.

```
ENCENDER luz_sala
AJUSTAR temperatura A 32
SI temperatura > 30 ENTONCES ENCENDER ventilador1
SI alarma1 == ACTIVADA ENTONCES NOTIFICAR "Alarma activada"
ENVIAR CORREO A "usuario@ejemplo.com" MENSAJE "Hola, esta es una prueba"
```

## Cómo ejecutarlo (Docker, recomendado)

Requisitos: [Docker Desktop](https://www.docker.com/products/docker-desktop/) abierto.

```bash
docker compose up --build
```

| Servicio | Dirección |
|---|---|
| Aplicación | http://localhost:3000 |
| API y documentación interactiva | http://localhost:8000/docs |
| Bandeja de correo de pruebas (Mailpit) | http://localhost:8025 |

Para detenerlo: `Ctrl + C` y luego `docker compose down`.
Para borrar también la base de datos: `docker compose down -v`.

## Cómo ejecutarlo sin Docker (desarrollo)

Requisitos: Python 3.12+ y Node.js 20+.

**Backend** (usa SQLite si no hay PostgreSQL):

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows  (en Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend** (en otra terminal):

```bash
cd frontend
npm install
npm run dev
```

Abre http://localhost:5173.

Para probar el correo sin Docker, levanta solo Mailpit: `docker compose up mailpit`.

## Pruebas automatizadas

```bash
cd backend
pytest -v
```

Incluyen las pruebas funcionales obligatorias del documento del proyecto
(`tests/test_funcionales.py`) y pruebas que demuestran que las optimizaciones
conservan el resultado (`tests/test_ir_y_optimizador.py`).
Para que corran automáticamente en GitHub en cada push, mueve
`docs/github-actions/pruebas.yml` a `.github/workflows/pruebas.yml`
(crea esas carpetas) antes de subir el repositorio.

## Estructura

```
SmartHome/
├── backend/
│   ├── app/
│   │   ├── lenguaje/        tokens.py, lexer.py, parser.py, ast.py
│   │   ├── semantica/       tabla_simbolos.py, analizador.py
│   │   ├── ir/              generador.py         (código intermedio)
│   │   ├── optimizador/     optimizador.py
│   │   ├── vm/              maquina.py           (motor de ejecución)
│   │   ├── servicios/       base_datos.py, correo.py
│   │   ├── compilador.py    une todas las etapas
│   │   └── main.py          API REST (FastAPI)
│   └── tests/
├── frontend/                React + TypeScript (Vite)
├── docs/
│   ├── DOCUMENTACION_TECNICA.md
│   └── PLAN_DE_EQUIPO.md
└── docker-compose.yml
```

## Documentación

- [Documentación técnica](docs/DOCUMENTACION_TECNICA.md): gramática, tokens, AST, tabla de
  símbolos, validaciones, código intermedio, optimizaciones, ejecutor y base de datos.
- [Plan de equipo](docs/PLAN_DE_EQUIPO.md): roles, ramas, tablero Kanban y guion de la demo.

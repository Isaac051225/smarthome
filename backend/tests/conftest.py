import os
import tempfile

# Base de datos temporal para las pruebas (antes de importar la app)
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/pruebas.db"

import pytest
from fastapi.testclient import TestClient

from app.compilador import compilar
from app.main import app, obtener_correo
from app.semantica.tabla_simbolos import DISPOSITIVOS_INICIALES, TablaSimbolos
from app.vm.maquina import CorreoFalso, MaquinaVirtual, RepositorioMemoria


@pytest.fixture
def tabla():
    return TablaSimbolos()


def correr(codigo: str, optimizar: bool = True):
    """Compila y ejecuta un programa sobre dispositivos en memoria."""
    r = compilar(codigo, TablaSimbolos(), optimizar=optimizar)
    repo, correo = RepositorioMemoria(DISPOSITIVOS_INICIALES), CorreoFalso()
    ejec = MaquinaVirtual(repo, correo).ejecutar(r["_ir_ejecutable"]) if r["exito"] else None
    return r, ejec, repo, correo


@pytest.fixture
def ejecutar():
    return correr


@pytest.fixture
def correo_falso():
    return CorreoFalso()


@pytest.fixture
def cliente(correo_falso):
    app.dependency_overrides[obtener_correo] = lambda: correo_falso
    with TestClient(app) as c:
        c.post("/api/reiniciar")
        yield c
    app.dependency_overrides.clear()

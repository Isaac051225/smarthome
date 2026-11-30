"""API REST de SmartHome (FastAPI)."""
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from . import compilador
from .semantica.tabla_simbolos import TIPOS_DISPOSITIVO, TablaSimbolos, operaciones_permitidas
from .servicios import base_datos as bd
from .servicios.correo import CorreoSMTP
from .vm.maquina import MaquinaVirtual


@asynccontextmanager
async def lifespan(app: FastAPI):
    # PostgreSQL puede tardar unos segundos en aceptar conexiones
    for intento in range(30):
        try:
            bd.inicializar()
            break
        except OperationalError:
            time.sleep(1)
    yield


app = FastAPI(title="SmartHome - CommandFlow", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


def obtener_sesion():
    with bd.SesionLocal() as s:
        yield s


def obtener_correo():
    return CorreoSMTP()


class Programa(BaseModel):
    codigo: str = Field(..., max_length=20_000, examples=["ENCENDER led1"])
    optimizar: bool = True
    ejecutar: bool = True


def _tabla(s: Session) -> TablaSimbolos:
    return TablaSimbolos(bd.RepositorioBD(s).listar())


def _dispositivos(s: Session) -> list[dict]:
    return [dict(d, operaciones=operaciones_permitidas(d["tipo"])) for d in bd.RepositorioBD(s).listar()]


@app.get("/api/salud")
def salud():
    return {"estado": "ok"}


@app.get("/api/dispositivos")
def listar_dispositivos(s: Session = Depends(obtener_sesion)):
    return _dispositivos(s)


@app.get("/api/tipos")
def listar_tipos():
    return {
        tipo: {**info, "operaciones": operaciones_permitidas(tipo)}
        for tipo, info in TIPOS_DISPOSITIVO.items()
    }


@app.get("/api/tabla-simbolos")
def tabla_simbolos(s: Session = Depends(obtener_sesion)):
    return _tabla(s).to_list()


@app.post("/api/ejecutar")
def ejecutar(p: Programa, s: Session = Depends(obtener_sesion), correo=Depends(obtener_correo)):
    resultado = compilador.compilar(p.codigo, _tabla(s), optimizar=p.optimizar)
    ir = resultado.pop("_ir_ejecutable")
    ejecucion = {"exito": False, "salida": [], "cambios": []}

    if resultado["exito"]:
        if p.ejecutar:
            vm = MaquinaVirtual(bd.RepositorioBD(s), correo)
            ejecucion = vm.ejecutar(ir)
        else:
            ejecucion = {"exito": True, "salida": [{"tipo": "info", "mensaje": "Programa válido (no ejecutado).", "linea": 0}], "cambios": []}
    else:
        ejecucion["salida"] = [{"tipo": "error", "mensaje": e["texto"], "linea": e["linea"]}
                               for e in resultado["errores"]]

    if p.ejecutar:
        s.add(bd.Ejecucion(codigo=p.codigo, exito=resultado["exito"] and ejecucion["exito"],
                           etapa_error=resultado["etapa_error"], salida=ejecucion["salida"]))
    s.commit()

    return {**resultado, "ejecucion": ejecucion, "dispositivos": _dispositivos(s)}


@app.get("/api/historial")
def historial(limite: int = 50, s: Session = Depends(obtener_sesion)):
    q = select(bd.Ejecucion).order_by(bd.Ejecucion.id.desc()).limit(min(limite, 200))
    return [e.to_dict() for e in s.scalars(q)]


@app.get("/api/notificaciones")
def notificaciones(limite: int = 50, s: Session = Depends(obtener_sesion)):
    q = select(bd.Notificacion).order_by(bd.Notificacion.id.desc()).limit(min(limite, 200))
    return [n.to_dict() for n in s.scalars(q)]


@app.post("/api/reiniciar")
def reiniciar(s: Session = Depends(obtener_sesion)):
    bd.reiniciar_dispositivos(s)
    s.commit()
    return _dispositivos(s)

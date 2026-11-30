"""Errores comunes a todas las etapas del compilador."""
from dataclasses import dataclass, asdict


@dataclass
class ErrorCompilacion(Exception):
    etapa: str          # "lexico" | "sintactico" | "semantico" | "ejecucion"
    mensaje: str
    linea: int = 0
    columna: int = 0
    categoria: str = ""  # p. ej. OPERACION_INCOMPATIBLE

    def __str__(self) -> str:
        nombres = {
            "lexico": "Error léxico",
            "sintactico": "Error sintáctico",
            "semantico": "Error semántico",
            "ejecucion": "Error de ejecución",
        }
        donde = ""
        if self.linea:
            donde = f" (línea {self.linea}" + (f", columna {self.columna})" if self.columna else ")")
        return f"{nombres.get(self.etapa, 'Error')}{donde}: {self.mensaje}"

    def to_dict(self) -> dict:
        d = asdict(self)
        d["texto"] = str(self)
        return d

"""Nodos del Árbol Sintáctico Abstracto (AST)."""
from dataclasses import dataclass, field


@dataclass
class Nodo:
    linea: int

    def to_dict(self) -> dict:
        datos = {"nodo": type(self).__name__}
        for nombre, valor in self.__dict__.items():
            if nombre == "linea":
                continue
            if isinstance(valor, Nodo):
                datos[nombre] = valor.to_dict()
            elif isinstance(valor, list):
                datos[nombre] = [v.to_dict() if isinstance(v, Nodo) else v for v in valor]
            else:
                datos[nombre] = valor
        datos["linea"] = self.linea
        return datos


@dataclass
class Programa(Nodo):
    instrucciones: list = field(default_factory=list)


@dataclass
class ComandoControl(Nodo):
    """ENCENDER / APAGAR / ACTIVAR / DESACTIVAR / ABRIR / CERRAR <id>"""
    operacion: str
    dispositivo: str


@dataclass
class Consultar(Nodo):
    dispositivo: str


@dataclass
class Listar(Nodo):
    pass


@dataclass
class Ajustar(Nodo):
    """AJUSTAR <id> A <numero>"""
    dispositivo: str
    valor: float


@dataclass
class Notificar(Nodo):
    mensaje: str


@dataclass
class EnviarCorreo(Nodo):
    destinatario: str
    mensaje: str


@dataclass
class Valor(Nodo):
    tipo: str   # "ESTADO" | "NUMERO"
    valor: object


@dataclass
class Comparacion(Nodo):
    dispositivo: str
    operador: str
    valor: Valor


@dataclass
class Condicional(Nodo):
    """SI <comparacion> ENTONCES <instruccion>"""
    condicion: Comparacion
    entonces: Nodo


@dataclass
class Repetir(Nodo):
    """REPETIR <n> VECES <instruccion>"""
    veces: object
    cuerpo: Nodo

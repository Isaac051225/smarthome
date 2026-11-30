"""Definición de los tokens del lenguaje SmartHome."""
from dataclasses import dataclass
from enum import Enum


class TipoToken(str, Enum):
    # Comandos de control de dispositivos
    ENCENDER = "ENCENDER"
    APAGAR = "APAGAR"
    ACTIVAR = "ACTIVAR"
    DESACTIVAR = "DESACTIVAR"
    ABRIR = "ABRIR"
    CERRAR = "CERRAR"
    # Otros comandos
    CONSULTAR = "CONSULTAR"
    LISTAR = "LISTAR"
    AJUSTAR = "AJUSTAR"
    NOTIFICAR = "NOTIFICAR"
    ENVIAR = "ENVIAR"
    SI = "SI"
    ENTONCES = "ENTONCES"
    REPETIR = "REPETIR"
    # Palabras auxiliares
    DISPOSITIVOS = "DISPOSITIVOS"
    CORREO = "CORREO"
    A = "A"
    MENSAJE = "MENSAJE"
    VECES = "VECES"
    # Valores de estado (ENCENDIDO, APAGADO, ABIERTA, ...)
    ESTADO = "ESTADO"
    # Tokens con valor
    IDENTIFICADOR = "IDENTIFICADOR"
    NUMERO = "NUMERO"
    CADENA = "CADENA"
    OP_REL = "OP_REL"
    # Estructura
    SALTO_LINEA = "SALTO_LINEA"
    FIN = "FIN"


# Palabras reservadas -> tipo de token
PALABRAS_RESERVADAS: dict[str, TipoToken] = {
    t.value: t
    for t in [
        TipoToken.ENCENDER, TipoToken.APAGAR, TipoToken.ACTIVAR, TipoToken.DESACTIVAR,
        TipoToken.ABRIR, TipoToken.CERRAR, TipoToken.CONSULTAR, TipoToken.LISTAR,
        TipoToken.AJUSTAR, TipoToken.NOTIFICAR, TipoToken.ENVIAR, TipoToken.SI,
        TipoToken.ENTONCES, TipoToken.REPETIR, TipoToken.DISPOSITIVOS, TipoToken.CORREO,
        TipoToken.A, TipoToken.MENSAJE, TipoToken.VECES,
    ]
}

# Valores de estado reconocidos como literales
ESTADOS = {
    "ENCENDIDO", "APAGADO",
    "ACTIVADA", "DESACTIVADA",
    "ABIERTA", "CERRADA",
}

# Comandos que cambian el estado de un dispositivo
COMANDOS_CONTROL = {
    TipoToken.ENCENDER, TipoToken.APAGAR, TipoToken.ACTIVAR,
    TipoToken.DESACTIVAR, TipoToken.ABRIR, TipoToken.CERRAR,
}

OPERADORES_RELACIONALES = {"==", "!=", ">", "<", ">=", "<="}


@dataclass
class Token:
    tipo: TipoToken
    lexema: str
    linea: int
    columna: int
    valor: object = None  # valor ya convertido (número, texto sin comillas, etc.)

    def to_dict(self) -> dict:
        return {
            "tipo": self.tipo.value,
            "lexema": self.lexema,
            "linea": self.linea,
            "columna": self.columna,
        }

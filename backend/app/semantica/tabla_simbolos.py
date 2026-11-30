"""Tabla de símbolos: registra los dispositivos disponibles, su tipo,
su estado y las operaciones que admiten."""
from dataclasses import dataclass

# Definición de cada tipo de dispositivo.
#   operaciones: comando -> estado resultante
#   estados: valores válidos del estado
#   numerico: si su estado es un número (sensores)
TIPOS_DISPOSITIVO: dict[str, dict] = {
    "LUZ": {
        "operaciones": {"ENCENDER": "ENCENDIDO", "APAGAR": "APAGADO"},
        "estados": ["ENCENDIDO", "APAGADO"],
        "numerico": False,
    },
    "VENTILADOR": {
        "operaciones": {"ENCENDER": "ENCENDIDO", "APAGAR": "APAGADO"},
        "estados": ["ENCENDIDO", "APAGADO"],
        "numerico": False,
    },
    "PUERTA": {
        "operaciones": {"ABRIR": "ABIERTA", "CERRAR": "CERRADA"},
        "estados": ["ABIERTA", "CERRADA"],
        "numerico": False,
    },
    "ALARMA": {
        "operaciones": {"ACTIVAR": "ACTIVADA", "DESACTIVAR": "DESACTIVADA"},
        "estados": ["ACTIVADA", "DESACTIVADA"],
        "numerico": False,
    },
    "SENSOR": {
        "operaciones": {},
        "estados": [],
        "numerico": True,
        "rango": (-50, 100),
    },
}

# Dispositivos con los que arranca el sistema
DISPOSITIVOS_INICIALES: list[dict] = [
    {"identificador": "led1", "nombre": "LED 1", "tipo": "LUZ", "estado": "APAGADO"},
    {"identificador": "led2", "nombre": "LED 2", "tipo": "LUZ", "estado": "APAGADO"},
    {"identificador": "luz_sala", "nombre": "Luz de la sala", "tipo": "LUZ", "estado": "APAGADO"},
    {"identificador": "luz_cocina", "nombre": "Luz de la cocina", "tipo": "LUZ", "estado": "APAGADO"},
    {"identificador": "ventilador1", "nombre": "Ventilador", "tipo": "VENTILADOR", "estado": "APAGADO"},
    {"identificador": "puerta_principal", "nombre": "Puerta principal", "tipo": "PUERTA", "estado": "CERRADA"},
    {"identificador": "alarma1", "nombre": "Alarma", "tipo": "ALARMA", "estado": "DESACTIVADA"},
    {"identificador": "temperatura", "nombre": "Sensor de temperatura", "tipo": "SENSOR", "estado": "25"},
]


def operaciones_permitidas(tipo: str) -> list[str]:
    info = TIPOS_DISPOSITIVO[tipo]
    ops = list(info["operaciones"].keys())
    if info["numerico"]:
        ops.append("AJUSTAR")
    ops.append("CONSULTAR")
    return ops


@dataclass
class Simbolo:
    identificador: str
    nombre: str
    tipo: str
    estado: str

    @property
    def operaciones(self) -> list[str]:
        return operaciones_permitidas(self.tipo)

    def to_dict(self) -> dict:
        return {
            "identificador": self.identificador,
            "nombre": self.nombre,
            "tipo": self.tipo,
            "estado": self.estado,
            "operaciones": self.operaciones,
        }


class TablaSimbolos:
    def __init__(self, dispositivos: list[dict] | None = None):
        self._simbolos: dict[str, Simbolo] = {}
        for d in dispositivos if dispositivos is not None else DISPOSITIVOS_INICIALES:
            self.registrar(Simbolo(d["identificador"], d.get("nombre", d["identificador"]),
                                   d["tipo"], str(d["estado"])))

    def registrar(self, simbolo: Simbolo) -> None:
        if simbolo.tipo not in TIPOS_DISPOSITIVO:
            raise ValueError(f"Tipo de dispositivo desconocido: {simbolo.tipo}")
        self._simbolos[simbolo.identificador] = simbolo

    def buscar(self, identificador: str) -> Simbolo | None:
        return self._simbolos.get(identificador)

    def existe(self, identificador: str) -> bool:
        return identificador in self._simbolos

    def todos(self) -> list[Simbolo]:
        return list(self._simbolos.values())

    def to_list(self) -> list[dict]:
        return [s.to_dict() for s in self._simbolos.values()]

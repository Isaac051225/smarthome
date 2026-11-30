"""Generación de código intermedio (IR).

Se usa un código de tres direcciones con temporales (t1, t2, ...) y
etiquetas (L1, L2, ...). Conjunto de instrucciones:

    SET_STATE      disp valor        Asigna el estado (o valor) de un dispositivo
    GET_STATE      tN disp           Lee el estado de un dispositivo en un temporal
    COMPARE        tM tN op valor    tM <- (tN op valor)
    JUMP_IF_FALSE  tM Lk             Si tM es falso, salta a la etiqueta Lk
    LABEL          Lk                Marca un destino de salto
    REPORT         disp tN           Informa a la interfaz el valor de tN
    LIST_DEVICES                     Informa la lista de dispositivos
    NOTIFY         "msg"             Registra una notificación
    SEND_EMAIL     "dest" "msg"      Solicita el envío de un correo
    HALT                             Fin de la ejecución
"""
from dataclasses import dataclass, field

# Instrucciones con efectos externos: nunca se eliminan ni reordenan
CON_EFECTOS_EXTERNOS = {"NOTIFY", "SEND_EMAIL"}


@dataclass
class InstruccionIR:
    op: str
    args: list = field(default_factory=list)
    linea: int = 0  # línea del programa fuente que la originó

    def __str__(self) -> str:
        partes = [self.op]
        for a in self.args:
            if isinstance(a, str) and (self.op in CON_EFECTOS_EXTERNOS):
                partes.append(f'"{a}"')
            else:
                partes.append(str(a))
        return " ".join(partes)

    def to_dict(self) -> dict:
        return {"op": self.op, "args": self.args, "linea": self.linea, "texto": str(self)}


class GeneradorIR:
    def __init__(self):
        self.codigo: list[InstruccionIR] = []
        self._temporales = 0
        self._etiquetas = 0

    def _temp(self) -> str:
        self._temporales += 1
        return f"t{self._temporales}"

    def _etiqueta(self) -> str:
        self._etiquetas += 1
        return f"L{self._etiquetas}"

    def _emitir(self, op: str, *args, linea: int = 0) -> None:
        self.codigo.append(InstruccionIR(op, list(args), linea))

    def generar(self, internas: list[dict]) -> list[InstruccionIR]:
        for instr in internas:
            self._instruccion(instr)
        self._emitir("HALT")
        return self.codigo

    def _instruccion(self, i: dict) -> None:
        tipo, linea = i["tipo"], i.get("linea", 0)

        if tipo == "CONTROL_DISPOSITIVO":
            self._emitir("SET_STATE", i["dispositivo"], i["estado_destino"], linea=linea)

        elif tipo == "AJUSTE":
            self._emitir("SET_STATE", i["dispositivo"], i["valor"], linea=linea)

        elif tipo == "CONSULTA":
            t = self._temp()
            self._emitir("GET_STATE", t, i["dispositivo"], linea=linea)
            self._emitir("REPORT", i["dispositivo"], t, linea=linea)

        elif tipo == "LISTADO":
            self._emitir("LIST_DEVICES", linea=linea)

        elif tipo == "NOTIFICACION":
            self._emitir("NOTIFY", i["mensaje"], linea=linea)

        elif tipo == "CORREO":
            self._emitir("SEND_EMAIL", i["destinatario"], i["mensaje"], linea=linea)

        elif tipo == "CONDICIONAL":
            c = i["condicion"]
            t_valor, t_cond, fin = self._temp(), self._temp(), self._etiqueta()
            self._emitir("GET_STATE", t_valor, c["dispositivo"], linea=linea)
            self._emitir("COMPARE", t_cond, t_valor, c["operador"], c["valor"], linea=linea)
            self._emitir("JUMP_IF_FALSE", t_cond, fin, linea=linea)
            self._instruccion(i["entonces"])
            self._emitir("LABEL", fin, linea=linea)

        elif tipo == "REPETICION":
            # n es una constante conocida en compilación: se expande el ciclo
            # (loop unrolling). Así no se necesitan contadores en la VM.
            for _ in range(i["veces"]):
                self._instruccion(i["cuerpo"])

        else:
            raise ValueError(f"Instrucción interna desconocida: {tipo}")


def generar_ir(internas: list[dict]) -> list[InstruccionIR]:
    return GeneradorIR().generar(internas)

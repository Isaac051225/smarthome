"""Optimización del código intermedio.

Las optimizaciones se aplican dentro de BLOQUES BÁSICOS: secuencias de
instrucciones sin saltos ni etiquetas en medio. Un bloque termina en
LABEL, JUMP_IF_FALSE o HALT. Dentro de un bloque todas las instrucciones
se ejecutan siempre juntas y en orden, por lo que se puede razonar sobre
ellas sin depender de qué rama tome el programa.

Optimización 1 - Eliminación de asignaciones redundantes
    SET_STATE d v  cuando ya se sabe que d vale v en ese punto del bloque.
    Válida porque SET_STATE es idempotente: asignar el mismo valor otra vez
    no cambia el estado. Ninguna otra instrucción de la IR modifica estados,
    así que el valor conocido se conserva hasta el fin del bloque.

Optimización 2 - Eliminación de asignaciones sobrescritas (almacenamiento muerto)
    SET_STATE d v1  seguido, en el mismo bloque, de  SET_STATE d v2  sin
    ninguna lectura de d entre ambos. El valor v1 nunca se observa:
      * no hay GET_STATE d ni LIST_DEVICES entre las dos asignaciones;
      * la interfaz solo se actualiza al terminar el programa, así que el
        estado transitorio no es visible;
      * NOTIFY y SEND_EMAIL se tratan como barreras (alguien externo podría
        observar el sistema en ese momento), por lo que no se optimiza a
        través de ellas.

Las instrucciones con efectos externos (NOTIFY, SEND_EMAIL) nunca se
eliminan ni se reordenan.
"""
from ..ir.generador import InstruccionIR

FIN_DE_BLOQUE = {"LABEL", "JUMP_IF_FALSE", "HALT"}
BARRERAS = {"NOTIFY", "SEND_EMAIL", "LIST_DEVICES"}


def _bloques_basicos(codigo: list[InstruccionIR]) -> list[list[int]]:
    """Devuelve listas de índices; LABEL inicia bloque, JUMP/HALT lo cierran."""
    bloques, actual = [], []
    for i, instr in enumerate(codigo):
        if instr.op == "LABEL":
            if actual:
                bloques.append(actual)
            bloques.append([i])
            actual = []
            continue
        actual.append(i)
        if instr.op in FIN_DE_BLOQUE:
            bloques.append(actual)
            actual = []
    if actual:
        bloques.append(actual)
    return bloques


def eliminar_redundantes(codigo: list[InstruccionIR]) -> tuple[list[InstruccionIR], list[dict]]:
    eliminar, reporte = set(), []
    for bloque in _bloques_basicos(codigo):
        conocido: dict[str, object] = {}
        for i in bloque:
            ins = codigo[i]
            if ins.op == "SET_STATE":
                disp, valor = ins.args
                if disp in conocido and conocido[disp] == valor:
                    eliminar.add(i)
                    reporte.append({
                        "optimizacion": "Eliminación de asignaciones redundantes",
                        "eliminada": str(ins),
                        "linea": ins.linea,
                        "motivo": f"'{disp}' ya vale {valor} en este punto; SET_STATE es idempotente.",
                    })
                else:
                    conocido[disp] = valor
    return [ins for i, ins in enumerate(codigo) if i not in eliminar], reporte


def eliminar_sobrescritas(codigo: list[InstruccionIR]) -> tuple[list[InstruccionIR], list[dict]]:
    eliminar, reporte = set(), []
    for bloque in _bloques_basicos(codigo):
        # Recorrido hacia atrás: 'pendientes' son los dispositivos que serán
        # sobrescritos más adelante sin ser leídos antes.
        pendientes: dict[str, InstruccionIR] = {}
        for i in reversed(bloque):
            ins = codigo[i]
            if ins.op == "SET_STATE":
                disp = ins.args[0]
                if disp in pendientes:
                    eliminar.add(i)
                    reporte.append({
                        "optimizacion": "Eliminación de asignaciones sobrescritas",
                        "eliminada": str(ins),
                        "linea": ins.linea,
                        "motivo": f"El valor se sobrescribe con '{pendientes[disp]}' sin leerse antes.",
                    })
                else:
                    pendientes[disp] = ins
            elif ins.op == "GET_STATE":
                pendientes.pop(ins.args[1], None)
            elif ins.op in BARRERAS:
                pendientes.clear()
    return [ins for i, ins in enumerate(codigo) if i not in eliminar], reporte


def optimizar(codigo: list[InstruccionIR]) -> tuple[list[InstruccionIR], list[dict]]:
    """Aplica ambas optimizaciones hasta que ya no haya cambios (punto fijo)."""
    reporte_total = []
    while True:
        antes = len(codigo)
        codigo, r1 = eliminar_redundantes(codigo)
        codigo, r2 = eliminar_sobrescritas(codigo)
        reporte_total += r1 + r2
        if len(codigo) == antes:
            return codigo, reporte_total

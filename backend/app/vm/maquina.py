"""Máquina virtual que ejecuta el código intermedio.

Para cada instrucción la VM:
  1. identifica la operación,
  2. obtiene el dispositivo,
  3. valida el estado solicitado,
  4. actualiza el estado,
  5. guarda el resultado (salida y lista de cambios),
  6. lo deja listo para notificar a la interfaz.

La VM no sabe nada de bases de datos ni de SMTP: recibe un repositorio
de dispositivos y un servicio de correo (inyección de dependencias). Así
se puede probar con implementaciones en memoria.
"""
from typing import Protocol

from ..ir.generador import InstruccionIR
from ..semantica.tabla_simbolos import TIPOS_DISPOSITIVO

MAX_PASOS = 10_000


class RepositorioDispositivos(Protocol):
    def obtener(self, identificador: str) -> dict | None: ...
    def actualizar_estado(self, identificador: str, estado: str) -> None: ...
    def listar(self) -> list[dict]: ...
    def registrar_notificacion(self, mensaje: str, tipo: str) -> None: ...


class ServicioCorreo(Protocol):
    def enviar(self, destinatario: str, mensaje: str) -> None: ...


class ErrorEjecucion(Exception):
    pass


class RepositorioMemoria:
    """Repositorio en memoria (pruebas y ejecución sin base de datos)."""

    def __init__(self, dispositivos: list[dict]):
        self.dispositivos = {d["identificador"]: dict(d, estado=str(d["estado"])) for d in dispositivos}
        self.notificaciones: list[dict] = []

    def obtener(self, identificador):
        return self.dispositivos.get(identificador)

    def actualizar_estado(self, identificador, estado):
        self.dispositivos[identificador]["estado"] = estado

    def listar(self):
        return list(self.dispositivos.values())

    def registrar_notificacion(self, mensaje, tipo):
        self.notificaciones.append({"mensaje": mensaje, "tipo": tipo})


class CorreoFalso:
    """Servicio de correo para pruebas: guarda los correos en una lista."""

    def __init__(self):
        self.enviados: list[tuple[str, str]] = []

    def enviar(self, destinatario, mensaje):
        self.enviados.append((destinatario, mensaje))


def _a_numero(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _comparar(a, op, b) -> bool:
    na, nb = _a_numero(a), _a_numero(b)
    if na is not None and nb is not None:
        a, b = na, nb
    else:
        a, b = str(a), str(b)
        if op not in ("==", "!="):
            raise ErrorEjecucion(f"No se puede usar '{op}' con valores no numéricos.")
    return {
        "==": a == b, "!=": a != b, ">": a > b,
        "<": a < b, ">=": a >= b, "<=": a <= b,
    }[op]


def _formatear(valor) -> str:
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    return str(valor)


class MaquinaVirtual:
    def __init__(self, repositorio: RepositorioDispositivos, correo: ServicioCorreo):
        self.repo = repositorio
        self.correo = correo

    def ejecutar(self, codigo: list[InstruccionIR]) -> dict:
        etiquetas = {ins.args[0]: i for i, ins in enumerate(codigo) if ins.op == "LABEL"}
        temporales: dict[str, object] = {}
        salida: list[dict] = []
        cambios: list[dict] = []
        pc, pasos, exito = 0, 0, True

        def emitir(tipo, mensaje, linea=0):
            salida.append({"tipo": tipo, "mensaje": mensaje, "linea": linea})

        while pc < len(codigo):
            pasos += 1
            if pasos > MAX_PASOS:
                emitir("error", "Se superó el número máximo de pasos de ejecución.")
                exito = False
                break
            ins = codigo[pc]
            pc += 1
            try:
                op = ins.op
                if op == "SET_STATE":
                    disp_id, valor = ins.args
                    disp = self._dispositivo(disp_id)
                    nuevo = self._validar_estado(disp, valor)
                    anterior = disp["estado"]
                    self.repo.actualizar_estado(disp_id, nuevo)
                    cambios.append({"dispositivo": disp_id, "anterior": anterior, "nuevo": nuevo})
                    emitir("ok", f"{disp['nombre']} ({disp_id}): {anterior} → {nuevo}", ins.linea)

                elif op == "GET_STATE":
                    destino, disp_id = ins.args
                    temporales[destino] = self._dispositivo(disp_id)["estado"]

                elif op == "COMPARE":
                    destino, origen, operador, valor = ins.args
                    temporales[destino] = _comparar(temporales[origen], operador, valor)

                elif op == "JUMP_IF_FALSE":
                    cond, etiqueta = ins.args
                    if not temporales[cond]:
                        pc = etiquetas[etiqueta]
                        emitir("info", "Condición falsa: no se ejecutó la acción.", ins.linea)
                    else:
                        emitir("info", "Condición verdadera.", ins.linea)

                elif op == "LABEL":
                    pass

                elif op == "REPORT":
                    disp_id, temp = ins.args
                    disp = self._dispositivo(disp_id)
                    emitir("consulta", f"{disp['nombre']} ({disp_id}): {temporales[temp]}", ins.linea)

                elif op == "LIST_DEVICES":
                    lineas = [f"{d['identificador']} [{d['tipo']}] = {d['estado']}" for d in self.repo.listar()]
                    emitir("consulta", "Dispositivos:\n" + "\n".join(lineas), ins.linea)

                elif op == "NOTIFY":
                    (mensaje,) = ins.args
                    self.repo.registrar_notificacion(mensaje, "NOTIFICACION")
                    emitir("notificacion", f"Notificación registrada: {mensaje}", ins.linea)

                elif op == "SEND_EMAIL":
                    destinatario, mensaje = ins.args
                    self.correo.enviar(destinatario, mensaje)
                    self.repo.registrar_notificacion(f"Correo a {destinatario}: {mensaje}", "CORREO")
                    emitir("correo", f"Correo enviado a {destinatario}", ins.linea)

                elif op == "HALT":
                    break

                else:
                    raise ErrorEjecucion(f"Instrucción desconocida: {op}")

            except ErrorEjecucion as e:
                emitir("error", f"Error de ejecución: {e}", ins.linea)
                exito = False
            except Exception as e:  # p. ej. el servidor SMTP no responde
                emitir("error", f"Error de ejecución en '{ins}': {e}", ins.linea)
                exito = False

        return {"exito": exito, "salida": salida, "cambios": cambios, "pasos": pasos}

    # --- validaciones en tiempo de ejecución -----------------------------
    def _dispositivo(self, identificador: str) -> dict:
        disp = self.repo.obtener(identificador)
        if disp is None:
            raise ErrorEjecucion(f"El dispositivo '{identificador}' ya no existe.")
        return disp

    def _validar_estado(self, disp: dict, valor) -> str:
        info = TIPOS_DISPOSITIVO[disp["tipo"]]
        if info["numerico"]:
            n = _a_numero(valor)
            minimo, maximo = info["rango"]
            if n is None or not (minimo <= n <= maximo):
                raise ErrorEjecucion(f"Valor inválido {valor} para {disp['identificador']}.")
            return _formatear(n)
        if valor not in info["estados"]:
            raise ErrorEjecucion(f"Estado {valor} inválido para {disp['identificador']} ({disp['tipo']}).")
        return valor

from app.ir.generador import InstruccionIR as I
from app.semantica.tabla_simbolos import DISPOSITIVOS_INICIALES
from app.vm.maquina import CorreoFalso, MaquinaVirtual, RepositorioMemoria


def vm():
    repo, correo = RepositorioMemoria(DISPOSITIVOS_INICIALES), CorreoFalso()
    return MaquinaVirtual(repo, correo), repo, correo


def test_set_state():
    m, repo, _ = vm()
    r = m.ejecutar([I("SET_STATE", ["led1", "ENCENDIDO"]), I("HALT")])
    assert r["exito"]
    assert repo.obtener("led1")["estado"] == "ENCENDIDO"
    assert r["cambios"] == [{"dispositivo": "led1", "anterior": "APAGADO", "nuevo": "ENCENDIDO"}]


def test_salto_condicional():
    m, repo, _ = vm()
    codigo = [
        I("GET_STATE", ["t1", "led1"]),
        I("COMPARE", ["t2", "t1", "==", "ENCENDIDO"]),
        I("JUMP_IF_FALSE", ["t2", "L1"]),
        I("SET_STATE", ["led1", "APAGADO"]),
        I("LABEL", ["L1"]),
        I("SET_STATE", ["led2", "ENCENDIDO"]),
        I("HALT"),
    ]
    m.ejecutar(codigo)
    assert repo.obtener("led2")["estado"] == "ENCENDIDO"


def test_comparacion_numerica():
    m, repo, _ = vm()
    m.ejecutar([
        I("SET_STATE", ["temperatura", 31]),
        I("GET_STATE", ["t1", "temperatura"]),
        I("COMPARE", ["t2", "t1", ">", 30]),
        I("JUMP_IF_FALSE", ["t2", "L1"]),
        I("SET_STATE", ["ventilador1", "ENCENDIDO"]),
        I("LABEL", ["L1"]),
        I("HALT"),
    ])
    assert repo.obtener("ventilador1")["estado"] == "ENCENDIDO"


def test_validacion_en_ejecucion():
    m, repo, _ = vm()
    r = m.ejecutar([I("SET_STATE", ["led1", "ABIERTA"]), I("SET_STATE", ["noexiste", "ENCENDIDO"]), I("HALT")])
    assert not r["exito"]
    assert repo.obtener("led1")["estado"] == "APAGADO"
    assert sum(1 for s in r["salida"] if s["tipo"] == "error") == 2


def test_correo_y_notificacion():
    m, repo, correo = vm()
    m.ejecutar([I("NOTIFY", ["hola"]), I("SEND_EMAIL", ["a@b.com", "msg"]), I("HALT")])
    assert correo.enviados == [("a@b.com", "msg")]
    assert [n["tipo"] for n in repo.notificaciones] == ["NOTIFICACION", "CORREO"]


def test_fallo_del_correo_no_detiene_el_programa():
    class CorreoCaido:
        def enviar(self, *_):
            raise ConnectionRefusedError("SMTP no disponible")

    repo = RepositorioMemoria(DISPOSITIVOS_INICIALES)
    r = MaquinaVirtual(repo, CorreoCaido()).ejecutar(
        [I("SEND_EMAIL", ["a@b.com", "x"]), I("SET_STATE", ["led1", "ENCENDIDO"]), I("HALT")]
    )
    assert not r["exito"]
    assert repo.obtener("led1")["estado"] == "ENCENDIDO"

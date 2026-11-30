"""Pruebas funcionales obligatorias (sección 16 del documento del proyecto),
ejecutadas contra la API completa: lenguaje + base de datos + VM."""


def ejecutar(cliente, codigo):
    r = cliente.post("/api/ejecutar", json={"codigo": codigo})
    assert r.status_code == 200
    return r.json()


def estado(datos, disp):
    return next(d["estado"] for d in datos["dispositivos"] if d["identificador"] == disp)


def test_encender_led(cliente):
    d = ejecutar(cliente, "ENCENDER led1")
    assert d["exito"] and estado(d, "led1") == "ENCENDIDO"


def test_apagar_led(cliente):
    ejecutar(cliente, "ENCENDER led1")
    d = ejecutar(cliente, "APAGAR led1")
    assert estado(d, "led1") == "APAGADO"


def test_activar_alarma(cliente):
    assert estado(ejecutar(cliente, "ACTIVAR alarma1"), "alarma1") == "ACTIVADA"


def test_desactivar_alarma(cliente):
    ejecutar(cliente, "ACTIVAR alarma1")
    assert estado(ejecutar(cliente, "DESACTIVAR alarma1"), "alarma1") == "DESACTIVADA"


def test_consultar(cliente):
    d = ejecutar(cliente, "CONSULTAR led1")
    assert any(s["tipo"] == "consulta" and "APAGADO" in s["mensaje"] for s in d["ejecucion"]["salida"])


def test_listar_dispositivos(cliente):
    d = ejecutar(cliente, "LISTAR DISPOSITIVOS")
    texto = d["ejecucion"]["salida"][0]["mensaje"]
    assert "led1" in texto and "alarma1" in texto and "ventilador1" in texto


def test_error_semantico_dispositivo_inexistente(cliente):
    d = ejecutar(cliente, "ENCENDER dispositivo99")
    assert d["etapa_error"] == "semantico"
    assert d["errores"][0]["categoria"] == "DISPOSITIVO_NO_DECLARADO"


def test_error_operacion_incompatible(cliente):
    d = ejecutar(cliente, "ENCENDER alarma1")
    assert d["errores"][0]["categoria"] == "OPERACION_INCOMPATIBLE"


def test_error_sintactico(cliente):
    assert ejecutar(cliente, "ENCENDER")["etapa_error"] == "sintactico"


def test_error_lexico(cliente):
    assert ejecutar(cliente, "ENCENDER led1@")["etapa_error"] == "lexico"


def test_notificar(cliente):
    ejecutar(cliente, 'NOTIFICAR "Prueba"')
    notis = cliente.get("/api/notificaciones").json()
    assert notis[0]["mensaje"] == "Prueba"


def test_enviar_correo(cliente, correo_falso):
    d = ejecutar(cliente, 'ENVIAR CORREO A "usuario@ejemplo.com" MENSAJE "Hola, esta es una prueba"')
    assert d["ejecucion"]["exito"]
    assert correo_falso.enviados == [("usuario@ejemplo.com", "Hola, esta es una prueba")]


def test_condicional(cliente):
    ejecutar(cliente, "ENCENDER led1")
    d = ejecutar(cliente, "SI led1 == ENCENDIDO ENTONCES APAGAR led1")
    assert estado(d, "led1") == "APAGADO"
    d = ejecutar(cliente, "SI led1 == ENCENDIDO ENTONCES APAGAR led1")  # ahora es falso
    assert estado(d, "led1") == "APAGADO"


def test_escenario_smarthome(cliente):
    d = ejecutar(cliente, "AJUSTAR temperatura A 32\nSI temperatura > 30 ENTONCES ENCENDER ventilador1\n"
                          "ENCENDER luz_sala\nCERRAR puerta_principal")
    assert estado(d, "ventilador1") == "ENCENDIDO"
    assert estado(d, "luz_sala") == "ENCENDIDO"


def test_persistencia_e_historial(cliente):
    ejecutar(cliente, "ENCENDER led2")
    assert estado({"dispositivos": cliente.get("/api/dispositivos").json()}, "led2") == "ENCENDIDO"
    hist = cliente.get("/api/historial").json()
    assert hist[0]["codigo"] == "ENCENDER led2" and hist[0]["exito"]


def test_solo_analizar_no_cambia_estado(cliente):
    r = cliente.post("/api/ejecutar", json={"codigo": "ENCENDER led1", "ejecutar": False}).json()
    assert r["exito"] and r["ir"]
    assert estado(r, "led1") == "APAGADO"

# Evidencia de pruebas · SmartHome

## 1. Pruebas automatizadas

El proyecto tiene **77 pruebas automatizadas** con `pytest`, organizadas por etapa del compilador.

| Archivo | Pruebas | Qué cubre |
|---|---|---|
| `test_lexer.py` | 10 | Tokens, comentarios, números de línea y errores léxicos |
| `test_parser.py` | 11 | Cada regla de la gramática, AST y recuperación de errores |
| `test_semantico.py` | 12 | Tabla de símbolos, acciones semánticas y cada tipo de error semántico |
| `test_ir_y_optimizador.py` | 22 | Código intermedio, cada optimización y que el resultado no cambie al optimizar |
| `test_vm.py` | 6 | Ejecución de instrucciones, saltos, validaciones y fallo del servidor de correo |
| `test_funcionales.py` | 16 | Las 13 pruebas funcionales obligatorias y escenarios completos, sobre la API |

### Cómo ejecutarlas

```bash
docker compose run --rm backend pytest -v
```

También se ejecutan solas en **GitHub Actions** con cada push y cada Pull Request
(pestaña *Actions* del repositorio).

### Resultado

```
tests/test_funcionales.py::test_encender_led PASSED
tests/test_funcionales.py::test_apagar_led PASSED
tests/test_funcionales.py::test_activar_alarma PASSED
tests/test_funcionales.py::test_desactivar_alarma PASSED
tests/test_funcionales.py::test_consultar PASSED
tests/test_funcionales.py::test_listar_dispositivos PASSED
tests/test_funcionales.py::test_error_semantico_dispositivo_inexistente PASSED
tests/test_funcionales.py::test_error_operacion_incompatible PASSED
tests/test_funcionales.py::test_error_sintactico PASSED
tests/test_funcionales.py::test_error_lexico PASSED
tests/test_funcionales.py::test_notificar PASSED
tests/test_funcionales.py::test_enviar_correo PASSED
tests/test_funcionales.py::test_condicional PASSED
tests/test_funcionales.py::test_escenario_smarthome PASSED
tests/test_funcionales.py::test_persistencia_e_historial PASSED
tests/test_funcionales.py::test_solo_analizar_no_cambia_estado PASSED
tests/test_ir_y_optimizador.py::test_ir_control PASSED
tests/test_ir_y_optimizador.py::test_ir_condicional PASSED
tests/test_ir_y_optimizador.py::test_ir_correo_y_notificacion PASSED
tests/test_ir_y_optimizador.py::test_ir_repetir_se_expande PASSED
tests/test_ir_y_optimizador.py::test_opt1_elimina_redundante PASSED
tests/test_ir_y_optimizador.py::test_opt1_repetir_colapsa PASSED
tests/test_ir_y_optimizador.py::test_opt2_elimina_sobrescrita PASSED
tests/test_ir_y_optimizador.py::test_opt2_no_elimina_si_hay_lectura PASSED
tests/test_ir_y_optimizador.py::test_opt2_no_cruza_condicional PASSED
tests/test_ir_y_optimizador.py::test_opt2_no_cruza_notificaciones PASSED
tests/test_ir_y_optimizador.py::test_no_elimina_efectos_externos PASSED
tests/test_ir_y_optimizador.py::test_optimizaciones_combinadas PASSED
tests/test_ir_y_optimizador.py::test_optimizacion_conserva_resultados[ENCENDER led1\nENCENDER led1] PASSED
tests/test_ir_y_optimizador.py::test_optimizacion_conserva_resultados[ENCENDER led1\nAPAGAR led1] PASSED
tests/test_ir_y_optimizador.py::test_optimizacion_conserva_resultados[ENCENDER led1\nAPAGAR led1\nENCENDER led1\nAPAGAR led2\nENCENDER led2] PASSED
tests/test_ir_y_optimizador.py::test_optimizacion_conserva_resultados[ENCENDER led1\nCONSULTAR led1\nAPAGAR led1\nCONSULTAR led1] PASSED
tests/test_ir_y_optimizador.py::test_optimizacion_conserva_resultados[ENCENDER led1\nSI led1 == ENCENDIDO ENTONCES APAGAR led1] PASSED
tests/test_ir_y_optimizador.py::test_optimizacion_conserva_resultados[AJUSTAR temperatura A 35\nAJUSTAR temperatura A 20\nSI temperatura > 30 ENTONCES ENCENDER ventilador1] PASSED
tests/test_ir_y_optimizador.py::test_optimizacion_conserva_resultados[AJUSTAR temperatura A 20\nAJUSTAR temperatura A 35\nSI temperatura > 30 ENTONCES ENCENDER ventilador1] PASSED
tests/test_ir_y_optimizador.py::test_optimizacion_conserva_resultados[ACTIVAR alarma1\nSI alarma1 == ACTIVADA ENTONCES NOTIFICAR "Alarma activada"\nDESACTIVAR alarma1] PASSED
tests/test_ir_y_optimizador.py::test_optimizacion_conserva_resultados[ENCENDER led1\nNOTIFICAR "x"\nAPAGAR led1\nENVIAR CORREO A "a@b.com" MENSAJE "y"] PASSED
tests/test_ir_y_optimizador.py::test_optimizacion_conserva_resultados[REPETIR 4 VECES ENCENDER luz_sala\nABRIR puerta_principal\nCERRAR puerta_principal\nLISTAR DISPOSITIVOS] PASSED
tests/test_lexer.py::test_comando_simple PASSED
tests/test_lexer.py::test_palabras_reservadas_sin_importar_mayusculas PASSED
tests/test_lexer.py::test_condicional_completo PASSED
tests/test_lexer.py::test_numeros_cadenas_y_operadores PASSED
tests/test_lexer.py::test_comentarios_y_lineas PASSED
tests/test_lexer.py::test_error_caracter_no_reconocido PASSED
tests/test_lexer.py::test_error_cadena_sin_cerrar PASSED
tests/test_lexer.py::test_error_operador_incompleto PASSED
tests/test_lexer.py::test_error_numero_mal_formado PASSED
tests/test_lexer.py::test_reporta_todos_los_errores PASSED
tests/test_parser.py::test_comando_valido PASSED
tests/test_parser.py::test_falta_identificador PASSED
tests/test_parser.py::test_ast_condicional PASSED
tests/test_parser.py::test_ast_a_diccionario PASSED
tests/test_parser.py::test_todas_las_instrucciones PASSED
tests/test_parser.py::test_lineas_vacias_permitidas PASSED
tests/test_parser.py::test_token_sobrante PASSED
tests/test_parser.py::test_instruccion_desconocida PASSED
tests/test_parser.py::test_listar_sin_dispositivos PASSED
tests/test_parser.py::test_condicional_incompleto PASSED
tests/test_parser.py::test_recuperacion_reporta_varios_errores PASSED
tests/test_semantico.py::test_tabla_de_simbolos PASSED
tests/test_semantico.py::test_accion_semantica_construye_instruccion PASSED
tests/test_semantico.py::test_dispositivo_inexistente PASSED
tests/test_semantico.py::test_sugerencia_de_nombre PASSED
tests/test_semantico.py::test_operacion_incompatible PASSED
tests/test_semantico.py::test_tipos_en_condicion PASSED
tests/test_semantico.py::test_condicion_valida PASSED
tests/test_semantico.py::test_correo_invalido PASSED
tests/test_semantico.py::test_mensaje_vacio PASSED
tests/test_semantico.py::test_ajuste_fuera_de_rango PASSED
tests/test_semantico.py::test_repeticiones_invalidas PASSED
tests/test_semantico.py::test_reporta_todos_los_errores PASSED
tests/test_vm.py::test_set_state PASSED
tests/test_vm.py::test_salto_condicional PASSED
tests/test_vm.py::test_comparacion_numerica PASSED
tests/test_vm.py::test_validacion_en_ejecucion PASSED
tests/test_vm.py::test_correo_y_notificacion PASSED
tests/test_vm.py::test_fallo_del_correo_no_detiene_el_programa PASSED
======================== 77 passed, 1 warning in 0.39s =========================
```

## 2. Escenarios funcionales obligatorios

Las 13 pruebas que pide el proyecto, ejecutadas sobre la API completa (lenguaje, base de
datos y máquina virtual), partiendo de los dispositivos en su estado inicial. Están
automatizadas en `backend/tests/test_funcionales.py`.

| # | Prueba | Entrada | Resultado esperado | Resultado obtenido | ¿Pasa? |
|---|---|---|---|---|---|
| 1 | Encender LED | `ENCENDER led1` | LED encendido | LED 1 (led1): APAGADO → ENCENDIDO | ✅ |
| 2 | Apagar LED | `APAGAR led1` | LED apagado | LED 1 (led1): ENCENDIDO → APAGADO | ✅ |
| 3 | Activar alarma | `ACTIVAR alarma1` | Alarma activada | Alarma (alarma1): DESACTIVADA → ACTIVADA | ✅ |
| 4 | Desactivar alarma | `DESACTIVAR alarma1` | Alarma desactivada | Alarma (alarma1): ACTIVADA → DESACTIVADA | ✅ |
| 5 | Consultar | `CONSULTAR led1` | Estado mostrado | LED 1 (led1): APAGADO | ✅ |
| 6 | Listar | `LISTAR DISPOSITIVOS` | Lista mostrada | Lista de los 8 dispositivos con su tipo y estado (led1 [LUZ] = APAGADO, …, temperatura [SENSOR] = 25) | ✅ |
| 7 | Error semántico | `ENCENDER dispositivo99` | Error semántico | Error semántico (línea 1): El dispositivo 'dispositivo99' no existe. | ✅ |
| 8 | Operación incompatible | `ENCENDER alarma1` | Error de operación incompatible | Error semántico (línea 1): Operación incompatible: no se puede ENCENDER 'alarma1' (tipo ALARMA). Operaciones permitidas: ACTIVAR, DESACTIVAR, CONSULTAR. | ✅ |
| 9 | Error sintáctico | `ENCENDER` | Error sintáctico | Error sintáctico (línea 1, columna 9): Se esperaba un identificador de dispositivo después de 'ENCENDER', se encontró el fin del programa. | ✅ |
| 10 | Error léxico | `ENCENDER led1@` | Error léxico | Error léxico (línea 1, columna 14): Carácter '@' no reconocido. | ✅ |
| 11 | Notificación | `NOTIFICAR "Prueba"` | Notificación registrada | Notificación registrada: Prueba | ✅ |
| 12 | Correo | `ENVIAR CORREO A "usuario@ejemplo.com" MENSAJE "Hola"` | Correo enviado | Correo enviado a usuario@ejemplo.com | ✅ |
| 13 | Condicional | `SI led1 == ENCENDIDO ENTONCES APAGAR led1` | Ejecución condicional | Condición verdadera. / LED 1 (led1): ENCENDIDO → APAGADO | ✅ |

## 3. Evidencia de las optimizaciones

Las optimizaciones no deben cambiar el resultado del programa. La prueba
`test_optimizacion_conserva_resultados` ejecuta 10 programas **con y sin** optimización y
compara el estado final de los dispositivos, las consultas, las notificaciones y los correos.
Las 10 coinciden.

Ejemplo:

```
Programa                 IR original                     IR optimizado
ENCENDER led1            SET_STATE led1 ENCENDIDO        SET_STATE led1 ENCENDIDO
ENCENDER led1            SET_STATE led1 ENCENDIDO        HALT
ENCENDER led2            SET_STATE led2 ENCENDIDO
APAGAR led2              SET_STATE led2 APAGADO          (se eliminan 2 instrucciones:
                         HALT                             una repetida y una sobrescrita)
```

## 4. Escenario completo de SmartHome

```
AJUSTAR temperatura A 32
SI temperatura > 30 ENTONCES ENCENDER ventilador1
ENCENDER luz_sala
CERRAR puerta_principal
```

Resultado: el ventilador y la luz de la sala quedan encendidos. Automatizado en
`test_escenario_smarthome`.

## 5. Capturas de pantalla

Guardar las capturas en `docs/evidencias/`:

- [ ] `pytest.png`: terminal con las 77 pruebas en verde
- [ ] `github-actions.png`: pestaña Actions con la ejecución en verde
- [ ] `panel.png`: aplicación con dispositivos encendidos
- [ ] `error-lexico.png`, `error-sintactico.png`, `error-semantico.png`
- [ ] `optimizacion.png`: pestaña Código intermedio con la IR original y la optimizada
- [ ] `mailpit.png`: correo recibido en http://localhost:8025
- [ ] `docker.png`: `docker compose up --build` funcionando

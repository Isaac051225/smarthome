# Documentación técnica · SmartHome

## 1. Descripción del sistema

SmartHome es una aplicación web que simula una casa inteligente. El usuario controla
dispositivos virtuales (luces, ventilador, puerta, alarma y un sensor de temperatura)
escribiendo instrucciones en un lenguaje propio. Cada programa pasa por las fases de un
compilador antes de ejecutarse:

1. **Análisis léxico**: convierte el texto en tokens.
2. **Análisis sintáctico**: verifica la estructura con una gramática y construye el AST.
3. **Análisis semántico**: comprueba con la tabla de símbolos que el programa tenga sentido.
4. **Código intermedio**: traduce a un código de tres direcciones.
5. **Optimización**: elimina instrucciones innecesarias sin cambiar el resultado.
6. **Ejecución**: una máquina virtual interpreta el código y modifica los dispositivos.

Si una fase encuentra errores, el proceso se detiene en esa fase y se reportan **todos**
los errores de esa fase con su línea (y columna en el caso léxico y sintáctico).

## 2. Arquitectura

```mermaid
flowchart LR
    subgraph Navegador
        UI[React + TypeScript<br/>Consola · Panel · Análisis]
    end
    subgraph Backend[Backend · FastAPI]
        API[API REST<br/>main.py]
        subgraph Lenguaje[Procesamiento del lenguaje]
            LEX[Lexer] --> PAR[Parser + AST] --> SEM[Analizador semántico] --> IR[Generador IR] --> OPT[Optimizador]
        end
        TS[(Tabla de símbolos)]
        VM[Máquina virtual]
    end
    PG[(PostgreSQL)]
    MP[Mailpit · SMTP]

    UI -- POST /api/ejecutar --> API
    API --> LEX
    TS -.-> SEM
    OPT --> VM
    VM --> PG
    VM --> MP
    PG -.-> TS
```

El **procesamiento del lenguaje** (carpetas `lenguaje`, `semantica`, `ir`, `optimizador`)
está separado de la **ejecución** (`vm`) y de la infraestructura (`servicios`). La VM recibe
el repositorio de dispositivos y el servicio de correo como dependencias, por eso se puede
probar con versiones en memoria y se pueden añadir comandos sin rehacer la arquitectura.

Flujo de una petición:

```mermaid
sequenceDiagram
    participant U as Usuario
    participant F as Frontend
    participant A as API
    participant C as Compilador
    participant V as VM
    participant B as Base de datos
    U->>F: escribe "ENCENDER led1"
    F->>A: POST /api/ejecutar
    A->>B: lee dispositivos
    A->>C: compilar(código, tabla de símbolos)
    C-->>A: tokens, AST, IR, IR optimizado
    A->>V: ejecutar(IR optimizado)
    V->>B: actualiza estados y notificaciones
    A->>B: guarda en historial
    A-->>F: resultado + dispositivos actualizados
    F-->>U: el LED se enciende en el panel
```

## 3. Catálogo de instrucciones

| Instrucción | Ejemplo | Resultado |
|---|---|---|
| `ENCENDER id` | `ENCENDER led1` | Enciende una luz o ventilador |
| `APAGAR id` | `APAGAR ventilador1` | Apaga una luz o ventilador |
| `ACTIVAR id` | `ACTIVAR alarma1` | Activa una alarma |
| `DESACTIVAR id` | `DESACTIVAR alarma1` | Desactiva una alarma |
| `ABRIR id` | `ABRIR puerta_principal` | Abre una puerta |
| `CERRAR id` | `CERRAR puerta_principal` | Cierra una puerta |
| `CONSULTAR id` | `CONSULTAR led1` | Muestra el estado actual |
| `LISTAR DISPOSITIVOS` | `LISTAR DISPOSITIVOS` | Muestra todos los dispositivos |
| `AJUSTAR id A n` | `AJUSTAR temperatura A 32` | Fija el valor de un sensor (simulación) |
| `NOTIFICAR "msg"` | `NOTIFICAR "Prueba"` | Registra una notificación |
| `ENVIAR CORREO A "dest" MENSAJE "msg"` | `ENVIAR CORREO A "a@b.com" MENSAJE "Hola"` | Envía un correo por SMTP |
| `SI cond ENTONCES instr` | `SI temperatura > 30 ENTONCES ENCENDER ventilador1` | Ejecución condicional |
| `REPETIR n VECES instr` | `REPETIR 3 VECES NOTIFICAR "Hola"` | Repetición (opcional en el proyecto) |

Reglas generales: una instrucción por línea; las líneas vacías se ignoran; `#` inicia un
comentario; las palabras reservadas no distinguen mayúsculas de minúsculas.

## 4. Gramática formal (EBNF)

```ebnf
programa      = { SALTO_LINEA } , [ instruccion , { SALTO_LINEA , { SALTO_LINEA } , instruccion } ] ,
                { SALTO_LINEA } , FIN ;

instruccion   = control | consultar | listar | ajustar | notificar
              | enviar_correo | condicional | repetir ;

control       = ( "ENCENDER" | "APAGAR" | "ACTIVAR" | "DESACTIVAR" | "ABRIR" | "CERRAR" ) ,
                IDENTIFICADOR ;
consultar     = "CONSULTAR" , IDENTIFICADOR ;
listar        = "LISTAR" , "DISPOSITIVOS" ;
ajustar       = "AJUSTAR" , IDENTIFICADOR , "A" , NUMERO ;
notificar     = "NOTIFICAR" , CADENA ;
enviar_correo = "ENVIAR" , "CORREO" , "A" , CADENA , "MENSAJE" , CADENA ;
condicional   = "SI" , condicion , "ENTONCES" , instruccion ;
condicion     = IDENTIFICADOR , OP_REL , valor ;
valor         = ESTADO | NUMERO ;
repetir       = "REPETIR" , NUMERO , "VECES" , instruccion ;
```

Definición léxica de los terminales:

```ebnf
IDENTIFICADOR = ( letra | "_" ) , { letra | digito | "_" } ;   (* que no sea palabra reservada *)
NUMERO        = [ "-" ] , digito , { digito } , [ "." , digito , { digito } ] ;
CADENA        = '"' , { cualquier carácter excepto '"' y salto de línea } , '"' ;
OP_REL        = "==" | "!=" | ">" | "<" | ">=" | "<=" ;
ESTADO        = "ENCENDIDO" | "APAGADO" | "ACTIVADA" | "DESACTIVADA" | "ABIERTA" | "CERRADA" ;
SALTO_LINEA   = "\n" ;
```

### Propiedades

- La gramática es **LL(1)**: cada alternativa de `instruccion` empieza con una palabra
  reservada distinta, y `valor` se decide con un token (ESTADO o NUMERO). Por eso se
  implementa con un **parser descendente recursivo** sin retroceso.
- No es ambigua: `condicional` y `repetir` contienen una sola instrucción, así que no
  existe el problema del "else colgante".
- Permite anidar: `SI a == ACTIVADA ENTONCES SI led1 == APAGADO ENTONCES ENCENDER led1`.

### Cómo se demuestra que la implementación respeta la gramática

- En `backend/app/lenguaje/parser.py` **cada regla es un método** con la regla EBNF
  copiada como comentario (`_control`, `_condicional`, `_condicion`, `_valor`, …).
- `tests/test_parser.py` prueba cada producción con una cadena válida y cadenas inválidas.

| Entrada | Resultado |
|---|---|
| `ENCENDER led1` | Válida |
| `ENCENDER` | Error sintáctico: se esperaba un identificador de dispositivo |
| `ENCENDER led1 led2` | Error sintáctico: se esperaba el fin de la línea |
| `LISTAR` | Error sintáctico: se esperaba la palabra 'DISPOSITIVOS' |
| `SI led1 == ENCENDIDO` | Error sintáctico: se esperaba la palabra 'ENTONCES' |
| `PRENDER led1` | Error sintáctico: instrucción desconocida |

**Recuperación de errores (modo pánico):** al encontrar un error, el parser lo registra,
descarta tokens hasta el siguiente `SALTO_LINEA` y continúa. Así se informan los errores
de todas las líneas en una sola ejecución.

## 5. Tokens reconocidos

| Token | Patrón / lexemas | Ejemplo |
|---|---|---|
| Palabras reservadas (un tipo cada una) | ENCENDER, APAGAR, ACTIVAR, DESACTIVAR, ABRIR, CERRAR, CONSULTAR, LISTAR, AJUSTAR, NOTIFICAR, ENVIAR, SI, ENTONCES, REPETIR, DISPOSITIVOS, CORREO, A, MENSAJE, VECES | `ENCENDER` |
| `ESTADO` | ENCENDIDO, APAGADO, ACTIVADA, DESACTIVADA, ABIERTA, CERRADA | `ENCENDIDO` |
| `IDENTIFICADOR` | `[A-Za-z_][A-Za-z0-9_]*` (se normaliza a minúsculas) | `luz_sala` |
| `NUMERO` | `-?[0-9]+(\.[0-9]+)?` | `32`, `-3.5` |
| `CADENA` | `"[^"\n]*"` | `"Hola"` |
| `OP_REL` | `== != > < >= <=` | `>=` |
| `SALTO_LINEA` | `\n` | |
| `FIN` | fin de la entrada | |

Se ignoran espacios, tabulaciones y comentarios (`# ...`).

### Autómata finito del analizador léxico

```mermaid
stateDiagram-v2
    [*] --> Inicio
    Inicio --> Inicio: espacio / tab
    Inicio --> Palabra: letra o _
    Palabra --> Palabra: letra, dígito o _
    Palabra --> [*]: otro → reservada / ESTADO / IDENTIFICADOR
    Inicio --> Entero: dígito o "-" seguido de dígito
    Entero --> Entero: dígito
    Entero --> Decimal: "." seguido de dígito
    Decimal --> Decimal: dígito
    Entero --> [*]: otro → NUMERO
    Decimal --> [*]: otro → NUMERO
    Entero --> Error: letra (número mal formado)
    Inicio --> Cadena: "
    Cadena --> Cadena: cualquier carácter excepto " y \n
    Cadena --> [*]: " → CADENA
    Cadena --> Error: \n o fin (cadena sin cerrar)
    Inicio --> Op: = ! < >
    Op --> [*]: "=" → OP_REL de 2 caracteres
    Op --> [*]: otro, si era < o > → OP_REL
    Op --> Error: otro, si era = o !
    Inicio --> Comentario: #
    Comentario --> Comentario: cualquier carácter excepto \n
    Comentario --> Inicio: \n
    Inicio --> Error: cualquier otro carácter
```

Errores léxicos detectados:

| Entrada | Error |
|---|---|
| `ENCENDER led1@` | Carácter '@' no reconocido (línea 1, columna 14) |
| `NOTIFICAR "hola` | Cadena sin cerrar |
| `SI led1 = ENCENDIDO ...` | Operador incompleto '=': ¿quisiste decir '=='? |
| `REPETIR 3x VECES ...` | Número mal formado '3x' |

## 6. Diseño del AST

Nodos (`backend/app/lenguaje/ast.py`):

| Nodo | Campos |
|---|---|
| `Programa` | `instrucciones: list` |
| `ComandoControl` | `operacion`, `dispositivo` |
| `Consultar` | `dispositivo` |
| `Listar` | (ninguno) |
| `Ajustar` | `dispositivo`, `valor` |
| `Notificar` | `mensaje` |
| `EnviarCorreo` | `destinatario`, `mensaje` |
| `Condicional` | `condicion: Comparacion`, `entonces: instrucción` |
| `Comparacion` | `dispositivo`, `operador`, `valor: Valor` |
| `Valor` | `tipo` (ESTADO o NUMERO), `valor` |
| `Repetir` | `veces`, `cuerpo: instrucción` |

Todos guardan la `linea` de origen para reportar errores.

Ejemplo: `SI led1 == ENCENDIDO ENTONCES APAGAR led1`

```mermaid
graph TD
    P[Programa] --> C[Condicional]
    C --> CMP["Comparacion (==)"]
    CMP --> D1[dispositivo: led1]
    CMP --> V["Valor ESTADO: ENCENDIDO"]
    C --> E["ComandoControl"]
    E --> O[operacion: APAGAR]
    E --> D2[dispositivo: led1]
```

El AST se puede ver en la pestaña **AST** de la aplicación.

## 7. Tabla de símbolos

Se construye en cada ejecución a partir de los dispositivos guardados en la base de
datos (`backend/app/semantica/tabla_simbolos.py`).

| Identificador | Tipo | Estado inicial | Operaciones permitidas |
|---|---|---|---|
| led1 | LUZ | APAGADO | ENCENDER, APAGAR, CONSULTAR |
| led2 | LUZ | APAGADO | ENCENDER, APAGAR, CONSULTAR |
| luz_sala | LUZ | APAGADO | ENCENDER, APAGAR, CONSULTAR |
| luz_cocina | LUZ | APAGADO | ENCENDER, APAGAR, CONSULTAR |
| ventilador1 | VENTILADOR | APAGADO | ENCENDER, APAGAR, CONSULTAR |
| puerta_principal | PUERTA | CERRADA | ABRIR, CERRAR, CONSULTAR |
| alarma1 | ALARMA | DESACTIVADA | ACTIVAR, DESACTIVAR, CONSULTAR |
| temperatura | SENSOR | 25 | AJUSTAR, CONSULTAR |

Cada **tipo** define qué operaciones acepta, a qué estado lleva cada operación y qué
estados son válidos:

| Tipo | Operación → estado | Estados válidos |
|---|---|---|
| LUZ, VENTILADOR | ENCENDER → ENCENDIDO, APAGAR → APAGADO | ENCENDIDO, APAGADO |
| PUERTA | ABRIR → ABIERTA, CERRAR → CERRADA | ABIERTA, CERRADA |
| ALARMA | ACTIVAR → ACTIVADA, DESACTIVAR → DESACTIVADA | ACTIVADA, DESACTIVADA |
| SENSOR | AJUSTAR → número | número entre -50 y 100 |

Para agregar un dispositivo basta con añadirlo a `DISPOSITIVOS_INICIALES`; para un tipo
nuevo, se agrega a `TIPOS_DISPOSITIVO`.

## 8. Validaciones semánticas

| Categoría | Cuándo ocurre | Ejemplo |
|---|---|---|
| `DISPOSITIVO_NO_DECLARADO` | El identificador no está en la tabla de símbolos (sugiere un nombre parecido) | `ENCENDER dispositivo99` |
| `OPERACION_INCOMPATIBLE` | El tipo del dispositivo no admite la operación | `ENCENDER alarma1` |
| `TIPOS_INCOMPATIBLES` | Se compara un estado con un número o al revés | `SI led1 == 30 ENTONCES ...` |
| `ESTADO_INVALIDO` | El estado no corresponde al tipo | `SI led1 == ABIERTA ENTONCES ...` |
| `OPERADOR_INVALIDO` | `>`, `<`, `>=`, `<=` aplicados a estados | `SI led1 > ENCENDIDO ENTONCES ...` |
| `VALOR_FUERA_DE_RANGO` | AJUSTAR fuera del rango del sensor | `AJUSTAR temperatura A 500` |
| `CORREO_INVALIDO` | El destinatario no tiene formato de correo | `ENVIAR CORREO A "hola" ...` |
| `MENSAJE_VACIO` | Mensaje vacío o solo con espacios | `NOTIFICAR " "` |
| `REPETICIONES_INVALIDAS` | REPETIR sin un entero entre 1 y 100 | `REPETIR 0 VECES ...` |

### Acciones semánticas

Para cada nodo del AST el analizador ejecuta acciones semánticas y construye la
**representación interna** de la instrucción:

```
Entrada:   ENCENDER led1

verificarDispositivo("led1")              → existe, tipo LUZ
verificarOperacion("ENCENDER", "led1")    → permitida
construirInstruccion("ENCENDER", "led1")  →

{
  "tipo": "CONTROL_DISPOSITIVO",
  "operacion": "ENCENDER",
  "dispositivo": "led1",
  "tipo_dispositivo": "LUZ",
  "estado_destino": "ENCENDIDO",
  "linea": 1
}
```

Tipos de representación interna: `CONTROL_DISPOSITIVO`, `CONSULTA`, `LISTADO`, `AJUSTE`,
`NOTIFICACION`, `CORREO`, `CONDICIONAL` (con `condicion` y `entonces`) y `REPETICION`
(con `veces` y `cuerpo`). Se pueden ver en la pestaña **Semántica**.

## 9. Representación intermedia (IR)

Código de **tres direcciones** con temporales (`t1`, `t2`, …) y etiquetas (`L1`, …).

| Instrucción | Formato | Descripción |
|---|---|---|
| `SET_STATE` | `SET_STATE disp valor` | Modifica el estado o valor de un dispositivo |
| `GET_STATE` | `GET_STATE tN disp` | Lee el estado de un dispositivo en un temporal |
| `COMPARE` | `COMPARE tM tN op valor` | tM ← (tN op valor) |
| `JUMP_IF_FALSE` | `JUMP_IF_FALSE tM Lk` | Si tM es falso, salta a Lk |
| `LABEL` | `LABEL Lk` | Destino de un salto |
| `REPORT` | `REPORT disp tN` | Informa a la interfaz el valor leído |
| `LIST_DEVICES` | `LIST_DEVICES` | Informa la lista de dispositivos |
| `NOTIFY` | `NOTIFY "msg"` | Registra una notificación |
| `SEND_EMAIL` | `SEND_EMAIL "dest" "msg"` | Solicita el envío de un correo |
| `HALT` | `HALT` | Finaliza la ejecución |

Traducción de cada construcción:

```
ENCENDER led1              →  SET_STATE led1 ENCENDIDO

CONSULTAR led1             →  GET_STATE t1 led1
                              REPORT led1 t1

SI led1 == ENCENDIDO       →  GET_STATE t1 led1
ENTONCES APAGAR led1          COMPARE t2 t1 == ENCENDIDO
                              JUMP_IF_FALSE t2 L1
                              SET_STATE led1 APAGADO
                              LABEL L1

REPETIR 3 VECES            →  NOTIFY "Hola"
NOTIFICAR "Hola"              NOTIFY "Hola"
                              NOTIFY "Hola"
```

`REPETIR` se traduce **expandiendo el ciclo** (loop unrolling): como `n` es una constante
conocida al compilar (máximo 100), no se necesitan contadores ni saltos hacia atrás, y la
ejecución siempre termina. Todo programa termina con `HALT`.

## 10. Optimizaciones

Ambas se aplican dentro de **bloques básicos**: secuencias sin saltos ni etiquetas en medio.
Un bloque termina en `LABEL`, `JUMP_IF_FALSE` o `HALT`. Dentro de un bloque todas las
instrucciones se ejecutan siempre, en orden; por eso se puede razonar sobre ellas sin
importar qué rama tome el programa. Se aplican repetidamente hasta que ya no hay cambios.

### Optimización 1: eliminación de asignaciones redundantes

```
ENCENDER led1        SET_STATE led1 ENCENDIDO        SET_STATE led1 ENCENDIDO
ENCENDER led1   →    SET_STATE led1 ENCENDIDO   →    HALT
                     HALT
```

Se recorre el bloque recordando el último valor asignado a cada dispositivo. Si un
`SET_STATE d v` asigna un valor que `d` ya tiene en ese punto, se elimina.

**Por qué conserva el comportamiento:** `SET_STATE` es una asignación **idempotente**:
asignar el mismo valor dos veces deja el mismo estado que asignarlo una vez, y no produce
otros efectos (el historial guarda el programa completo, no un evento por cada cambio).
Ninguna otra instrucción de la IR modifica estados, así que el valor recordado sigue siendo
correcto hasta el fin del bloque. Al cruzar una etiqueta se olvida todo, porque se puede
llegar a ella desde varios caminos.

### Optimización 2: eliminación de asignaciones sobrescritas

```
ENCENDER led1        SET_STATE led1 ENCENDIDO        SET_STATE led1 APAGADO
APAGAR led1     →    SET_STATE led1 APAGADO     →    HALT
                     HALT
```

Se recorre el bloque **de atrás hacia adelante** guardando los dispositivos que "serán
sobrescritos". Un `SET_STATE d` se elimina si `d` será sobrescrito más adelante sin que
nadie lo lea antes.

**Por qué conserva el comportamiento:** el valor eliminado nunca se observa, porque:
- no hay un `GET_STATE d` (lectura) entre las dos asignaciones;
- no hay `LIST_DEVICES` (que lee todos los dispositivos);
- la interfaz solo se actualiza **al terminar** el programa, así que el estado transitorio
  no es visible;
- `NOTIFY` y `SEND_EMAIL` se tratan como **barreras**: alguien podría revisar la casa
  justo cuando llega la notificación, así que no se optimiza a través de ellas.

Casos en los que **no** se aplica:

```
ENCENDER led1              ENCENDER led1                  ENCENDER led1
CONSULTAR led1             NOTIFICAR "Luz encendida"      SI led1 == ENCENDIDO ENTONCES ...
APAGAR led1                APAGAR led1
(hay una lectura)          (barrera)                      (otro bloque básico)
```

### Restricción sobre efectos externos

`NOTIFY` y `SEND_EMAIL` **nunca se eliminan ni se reordenan**: ninguna optimización los
toca. Por eso `REPETIR 3 VECES NOTIFICAR "x"` genera tres notificaciones aun con la
optimización activa.

### Evidencia de que se conserva el resultado

`tests/test_ir_y_optimizador.py::test_optimizacion_conserva_resultados` ejecuta 10
programas **con y sin** optimización sobre dispositivos idénticos y comprueba que coinciden
el estado final de todos los dispositivos, las consultas, las notificaciones y los correos.
En la aplicación se puede desactivar "Optimizar" para comparar, y la pestaña
**Código intermedio** muestra la IR original, la optimizada y qué se eliminó y por qué.

## 11. Funcionamiento del ejecutor (máquina virtual)

`backend/app/vm/maquina.py`. La VM tiene un contador de programa (`pc`), un diccionario
de temporales y un mapa de etiquetas a posiciones. Ejecuta instrucción por instrucción:

| Instrucción | Acción de la VM |
|---|---|
| `SET_STATE` | 1) identifica la operación, 2) obtiene el dispositivo, 3) valida que el estado sea válido para su tipo, 4) lo actualiza, 5) guarda el cambio y 6) genera el mensaje para la interfaz |
| `GET_STATE` | Lee el estado en un temporal |
| `COMPARE` | Compara numéricamente si ambos valores son números; si no, como texto (solo `==`/`!=`) |
| `JUMP_IF_FALSE` | Si el temporal es falso, `pc` ← posición de la etiqueta |
| `REPORT`, `LIST_DEVICES` | Agregan una línea de consulta a la salida |
| `NOTIFY` | Guarda la notificación en la base de datos |
| `SEND_EMAIL` | Llama al servicio de correo (SMTP → Mailpit) y lo registra |
| `HALT` | Termina |

Protecciones:
- Valida en tiempo de ejecución que el dispositivo exista y que el estado sea válido
  (doble verificación por si la base de datos cambió).
- Límite de 10 000 pasos.
- Si una instrucción falla (por ejemplo, el servidor de correo está apagado), se reporta el
  error y se continúa con las siguientes.

La VM devuelve `{exito, salida, cambios, pasos}`. La API guarda todo en una sola
transacción y responde con los dispositivos actualizados para que el panel se refresque.

## 12. Modelo de base de datos

```mermaid
erDiagram
    DISPOSITIVOS {
        varchar identificador PK
        varchar nombre
        varchar tipo
        varchar estado
        timestamp actualizado
    }
    HISTORIAL {
        int id PK
        timestamp fecha
        text codigo
        boolean exito
        varchar etapa_error
        json salida
    }
    NOTIFICACIONES {
        int id PK
        timestamp fecha
        varchar tipo "NOTIFICACION o CORREO"
        text mensaje
    }
```

- `dispositivos`: estado persistente de la casa (alimenta la tabla de símbolos).
- `historial`: cada programa ejecutado, si tuvo éxito, en qué etapa falló y su salida.
- `notificaciones`: notificaciones y correos enviados.

Las tablas se crean automáticamente al iniciar el backend (SQLAlchemy). En Docker se usa
PostgreSQL; en desarrollo local, SQLite.

## 13. API REST

Documentación interactiva en http://localhost:8000/docs.

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/dispositivos` | Lista de dispositivos con estado y operaciones |
| GET | `/api/tabla-simbolos` | Tabla de símbolos actual |
| GET | `/api/tipos` | Tipos de dispositivo y sus reglas |
| POST | `/api/ejecutar` | Compila y ejecuta. Cuerpo: `{"codigo": "...", "optimizar": true, "ejecutar": true}`. Con `ejecutar: false` solo analiza |
| GET | `/api/historial` | Últimas ejecuciones |
| GET | `/api/notificaciones` | Últimas notificaciones y correos |
| POST | `/api/reiniciar` | Regresa los dispositivos a su estado inicial |

La respuesta de `/api/ejecutar` incluye `tokens`, `ast`, `representacion_semantica`, `ir`,
`ir_optimizado`, `optimizaciones`, `errores`, `ejecucion` y `dispositivos`.

## 14. Instrucciones de instalación

### Requisitos

- Windows 10/11, macOS o Linux con al menos 8 GB de RAM.
- [Docker Desktop](https://www.docker.com/products/docker-desktop/). En Windows necesita WSL 2:
  si Docker indica que no está instalado, ejecutar `wsl --install` en PowerShell como
  administrador y reiniciar la computadora.
- Git, para clonar el repositorio.

### Instalación con Docker (recomendada)

```bash
git clone https://github.com/Isaac051225/smarthome.git
cd smarthome
docker compose up --build
```

La primera vez tarda varios minutos. Cuando el backend muestre
`Uvicorn running on http://0.0.0.0:8000`, el sistema está listo:

| Servicio | Dirección |
|---|---|
| Aplicación | http://localhost:3000 |
| API y documentación interactiva | http://localhost:8000/docs |
| Bandeja de correo de pruebas (Mailpit) | http://localhost:8025 |

Docker Compose levanta cuatro contenedores: `postgres` (base de datos), `mailpit`
(servidor SMTP de pruebas), `backend` (FastAPI) y `frontend` (React servido con nginx).
Las tablas y los dispositivos iniciales se crean solos al arrancar el backend.

Para detener el sistema: `Ctrl + C` y después `docker compose down`.
Para borrar también los datos guardados: `docker compose down -v`.

### Ejecutar las pruebas automatizadas

Con el sistema levantado, en otra terminal:

```bash
docker compose run --rm backend pytest -v
```

### Instalación sin Docker (desarrollo)

Requiere Python 3.12+ y Node.js 20+. Sin PostgreSQL, el backend usa SQLite automáticamente.

```bash
# Backend
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend (en otra terminal)
cd frontend
npm install
npm run dev                      # http://localhost:5173
```

### Problemas comunes

| Problema | Solución |
|---|---|
| "WSL is not installed" al abrir Docker | `wsl --install` en PowerShell como administrador y reiniciar |
| `docker` no se reconoce como comando | Abrir Docker Desktop y reiniciar VS Code o la terminal |
| Puerto 3000, 8000, 5432 u 8025 ocupado | Cerrar el programa que lo usa o cambiar el puerto en `docker-compose.yml` |
| La página muestra "No se pudo conectar con el backend" | Esperar a que el backend termine de arrancar y recargar |

## 15. Pruebas

| Archivo | Qué prueba |
|---|---|
| `test_lexer.py` | Tokens, comentarios, líneas y errores léxicos |
| `test_parser.py` | Cada producción de la gramática, AST y recuperación de errores |
| `test_semantico.py` | Tabla de símbolos, acciones semánticas y cada categoría de error |
| `test_ir_y_optimizador.py` | Generación de IR, cada optimización y preservación de resultados |
| `test_vm.py` | Ejecución de cada instrucción, saltos, validaciones y fallos de correo |
| `test_funcionales.py` | Las 13 pruebas funcionales obligatorias del proyecto, sobre la API completa |

La salida de las pruebas y los escenarios funcionales están en
[EVIDENCIA_PRUEBAS.md](EVIDENCIA_PRUEBAS.md).

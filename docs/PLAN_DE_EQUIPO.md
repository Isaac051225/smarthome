# Plan de equipo

## 1. Roles y archivos de cada quien

Cada integrante es responsable de una parte del código y debe poder explicarla en la demo.

| Rol | Archivos | Debe saber explicar |
|---|---|---|
| Líder técnico | `docker-compose.yml`, `backend/app/compilador.py`, `README.md` | Arquitectura y cómo se conectan las etapas |
| Desarrollador de lenguaje | `backend/app/lenguaje/*`, `tests/test_lexer.py`, `tests/test_parser.py` | Gramática, autómata del lexer, parser descendente recursivo, AST |
| Desarrollador semántico | `backend/app/semantica/*`, `backend/app/ir/*`, `tests/test_semantico.py` | Tabla de símbolos, acciones semánticas, código intermedio |
| Ejecución y DevOps | `backend/app/optimizador/*`, `backend/app/vm/*`, `tests/test_ir_y_optimizador.py`, `tests/test_vm.py`, Dockerfiles, `.github/` | Optimizaciones y su justificación, máquina virtual, Docker |
| Backend | `backend/app/main.py`, `backend/app/servicios/*`, `tests/test_funcionales.py` | API REST, base de datos, envío de correo |
| Frontend | `frontend/src/*` | Consola, panel de dispositivos, vista de análisis |

En equipos de cinco: el líder técnico también toma Backend.

## 2. Repositorio y ramas

```
main         versión estable (solo se entra por Pull Request)
develop      integración
feature/lexer
feature/parser
feature/semantic
feature/ir
feature/optimizer
feature/executor
feature/api
feature/frontend
feature/docker
```

### Primera vez (solo el líder)

```bash
cd SmartHome
git init
git add .
git commit -m "Estructura inicial del proyecto"
git branch -M main
git remote add origin https://github.com/USUARIO/smarthome.git
git push -u origin main
git checkout -b develop
git push -u origin develop
```

Luego invita a los demás en GitHub: **Settings → Collaborators**.

### Trabajo diario (cada integrante)

```bash
git clone https://github.com/USUARIO/smarthome.git
cd smarthome
git checkout develop
git checkout -b feature/lexer          # tu rama

# ... trabajas en tus archivos ...
git add backend/app/lenguaje
git commit -m "lexer: reconoce operadores relacionales de dos caracteres"
git push -u origin feature/lexer
```

Después, en GitHub, abre un **Pull Request** de tu rama hacia `develop`, pide que otro
integrante lo revise y lo apruebe antes de hacer merge.

Commits descriptivos: `componente: qué cambió`. Ejemplos:
`parser: agrega recuperación de errores en modo pánico`,
`vm: valida estados en tiempo de ejecución`,
`frontend: anima el ventilador cuando está encendido`.

## 3. Tablero Kanban (GitHub Projects)

Columnas: **Pendiente · En progreso · En revisión · Terminado**.

Cada tarjeta lleva descripción, responsable y criterios de aceptación. Tarjetas sugeridas:

| Semana | Tarjeta | Responsable | Criterios de aceptación |
|---|---|---|---|
| 1 | Definir catálogo de comandos | Lenguaje | Tabla de comandos en la documentación |
| 1 | Escribir la gramática EBNF | Lenguaje | Gramática documentada y revisada por el equipo |
| 1 | Implementar lexer | Lenguaje | `ENCENDER led1@` da error léxico con línea y columna; pasan `test_lexer.py` |
| 1 | Implementar parser y AST | Lenguaje | `ENCENDER` da error sintáctico; el AST del condicional es correcto |
| 1 | Crear repositorio, ramas y tablero | Líder | Repositorio con `main`, `develop` y colaboradores |
| 1 | Diagrama de arquitectura | Líder | Diagrama en la documentación |
| 2 | Tabla de símbolos | Semántico | Registra ≥ 3 dispositivos con tipo, estado y operaciones |
| 2 | Validaciones semánticas | Semántico | `ENCENDER dispositivo99` y `ENCENDER alarma1` dan errores distintos |
| 2 | API REST | Backend | `POST /api/ejecutar` responde tokens, AST y errores |
| 2 | Persistencia en PostgreSQL | Backend | Los estados sobreviven a reiniciar el backend |
| 2 | Consola de instrucciones | Frontend | Se escribe un programa y se ve la salida |
| 2 | Panel de dispositivos | Frontend | Cada tipo de dispositivo cambia visualmente de estado |
| 3 | Generador de IR | Semántico | El condicional produce GET_STATE, COMPARE, JUMP_IF_FALSE y LABEL |
| 3 | Optimización 1 (redundantes) | Ejecución | `ENCENDER led1` dos veces produce un solo SET_STATE |
| 3 | Optimización 2 (sobrescritas) | Ejecución | `ENCENDER led1` + `APAGAR led1` produce solo el segundo |
| 3 | Máquina virtual | Ejecución | Ejecuta todas las instrucciones de la IR |
| 3 | Notificaciones y correo con Mailpit | Backend | El correo aparece en http://localhost:8025 |
| 3 | Vista de tokens, AST e IR | Frontend | Pestañas con cada etapa del compilador |
| 4 | Pruebas automatizadas | Todos | `pytest` pasa completo; GitHub Actions en verde |
| 4 | Docker Compose | Ejecución | `docker compose up --build` levanta todo en otra computadora |
| 4 | Documentación técnica | Líder | Todas las secciones que pide el proyecto |
| 4 | Ensayo de la demostración | Todos | Guion completo en menos de 15 minutos |

## 4. Guion de la demostración

1. `docker compose up --build` y abrir http://localhost:3000.
2. **Control básico:** `ENCENDER led1`, `APAGAR led1`, `ACTIVAR alarma1`, `DESACTIVAR alarma1`.
3. **Consultas:** `CONSULTAR led1` y `LISTAR DISPOSITIVOS`.
4. **Errores**, uno por etapa (botones de ejemplo): léxico `ENCENDER led1@`, sintáctico
   `ENCENDER`, semántico `ENCENDER dispositivo99` y `ENCENDER alarma1`.
5. **Condicional:** mover el control de temperatura a 32 y ejecutar
   `SI temperatura > 30 ENTONCES ENCENDER ventilador1`: el ventilador empieza a girar.
   Repetir con `SI led1 == ENCENDIDO ENTONCES APAGAR led1`.
6. **Notificación y correo:** `NOTIFICAR "Prueba"` y el ejemplo de correo; abrir Mailpit
   y mostrar el correo recibido.
7. **Compilador por dentro:** con el ejemplo "Optimizable", mostrar Tokens, AST,
   Semántica y Código intermedio (IR original contra IR optimizado y el motivo de cada
   eliminación). Desactivar "Optimizar" y mostrar que el resultado es el mismo.
8. **Pruebas:** `cd backend && pytest -v`.
9. **Repositorio y Kanban:** ramas, Pull Requests y tablero.

## 5. Preguntas que probablemente hará el profesor

- ¿Por qué su gramática es LL(1)? → Cada instrucción empieza con una palabra reservada
  diferente, y con un token se sabe qué regla aplicar.
- ¿Qué diferencia hay entre un error sintáctico y uno semántico? → `ENCENDER` está mal
  formado (falta un token); `ENCENDER alarma1` está bien formado, pero no tiene sentido
  para una alarma.
- ¿Para qué sirve la tabla de símbolos? → Saber qué dispositivos existen, de qué tipo
  son y qué operaciones aceptan.
- ¿Por qué no se puede eliminar `ENCENDER led1` en `ENCENDER led1 / CONSULTAR led1 / APAGAR led1`?
  → Porque `CONSULTAR` lee el valor intermedio; eliminarlo cambiaría lo que se muestra.
- ¿Por qué no se optimizan los correos? → Tienen efectos externos: cada uno es un
  correo real que alguien recibe.
- ¿Cómo implementaron REPETIR? → Expandiendo el ciclo al compilar, porque n es constante.
- ¿Qué hace la máquina virtual con un JUMP_IF_FALSE? → Si el temporal es falso, cambia el
  contador de programa a la posición de la etiqueta.

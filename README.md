# Verificación de trabajo hecho con IA

Este repositorio construye, patrón por patrón y con evidencia, el sistema de
verificación que permite dirigir a un agente de IA sin leer cada línea que
escribe: oráculos que puedan contradecirlo, y convenciones que hagan que el
propio agente produzca la evidencia de su trabajo.

## El problema

Un ecosistema de agentes que revisan a otros agentes tiene un techo: todos
comparten el mismo sesgo. Dos jueces del mismo modelo, ciegos entre sí, leyendo
el mismo código, coinciden también en lo que no entienden. La confirmación
cruzada entre dos instancias del mismo criterio no es evidencia independiente:
es la misma opinión emitida dos veces.

Un oráculo es algo que puede contradecir al modelo sin pedirle permiso: un test
que falla, una captura, una consulta que devuelve una fila de más. La diferencia
entre revisar y verificar es exactamente esa.

## Regla de admisión

> Un patrón entra a este repositorio cuando ya resolvió un problema real en un
> proyecto real. No antes.

Cada patrón entra con tres cosas, siempre las mismas:

1. **El dolor concreto** — qué se rompió, qué se pasó por alto, qué se revisó mal.
2. **El artefacto mínimo** — lo más pequeño que haga el trabajo.
3. **La evidencia** — qué ocurrió al usarlo; qué detectó que antes se escapaba.

Lo que no cumple las tres va a [`hipotesis/`](hipotesis/). La regla se aplica al
propio repositorio: escribir una convención porque suena bien es opinión, y es
justamente lo que este repositorio existe para evitar.

## Vocabulario

| Término | Definición |
| --- | --- |
| **Oráculo** | Fuente capaz de contradecir al agente sin depender de su criterio: un test, una captura, una medición, un esquema. |
| **Artefacto de evidencia** | Salida material y revisable que el agente produce al terminar una tarea, destinada a que una persona verifique en segundos. |
| **Opinión** | Juicio emitido por un modelo sobre su propio trabajo o el de otro modelo del mismo tipo. Útil, pero no es evidencia. |
| **Protocolo de entrega** | Lo que un agente debe dejar escrito al terminar, además del código. |

## Arsenal

Este repositorio no aspira a inventar todo. La mayor parte del trabajo bueno en
esta área ya está hecha por otros, y copiarla sería empeorarla: una copia nace
desactualizada y nadie se entera. Así que el arsenal tiene dos capas, y la
diferencia entre ellas es quién puso la evidencia.

### Instalado

Herramientas de terceros, mantenidas por sus autores. Acá van enlaces, nunca
copias.

| Herramienta | Qué hace | Estado |
| --- | --- | --- |
| [Engram](https://github.com/Gentleman-Programming/engram) | Memoria persistente entre sesiones del agente | En uso |
| [Agent Teams Lite](https://github.com/Gentleman-Programming/agent-teams-lite) | Desarrollo dirigido por especificación con subagentes (las skills `sdd-*`) | En uso |
| [Superpowers](https://github.com/anthropics/claude-plugins-official) | Protocolos de trabajo: brainstorming, depuración sistemática, verificación previa | En uso |
| [Gentleman-Skills](https://github.com/Gentleman-Programming/Gentleman-Skills) | Skills por framework, curadas y de comunidad | Referencia; se instala lo que haga falta |
| [Guardian Angel](https://github.com/Gentleman-Programming/gentleman-guardian-angel) | Revisión de código agnóstica al proveedor | Por evaluar → [hipótesis](hipotesis/revision-multiproveedor.md) |

### En el radar

Trabajo ajeno que resuelve problemas de este repositorio y todavía no se probó.
Está acá para no reinventarlo.

| Fuente | Qué aporta |
| --- | --- |
| [Acceptance Pipeline Specification](https://github.com/unclebob/Acceptance-Pipeline-Specification) | Mutación de aceptación: cambiar los valores de ejemplo de un Gherkin y ver si el test sigue pasando. Si pasa, el test no estaba conectado a nada. |
| [clj-mutate](https://github.com/unclebob/clj-mutate) · [dependency-checker](https://github.com/unclebob/dependency-checker) | Oráculos mecánicos: mutación y verificación de dependencias entre módulos |
| [Receipt-Driven Development](https://github.com/Gentleman-Programming/gentle-ai) | Protocolo transaccional que prueba que la revisión ocurrió y quién autorizó la entrega |

### Las tres familias

Ordenar lo ajeno sirvió para ver dónde está el hueco:

| Familia | Qué es | Dónde vive |
| --- | --- | --- |
| **Mecánicos** | Fallan solos, sin que nadie opine: tests, mutación, verificadores | Uncle Bob |
| **De juicio** | Otro modelo opinando sobre el trabajo | Guardian Angel, RDD |
| **Perceptuales** | Un artefacto que una persona verifica en segundos | Casi vacía |

La tercera es la única donde quien decide es una persona mirando, y es la que
este repositorio construye.

## Patrones

Lo propio: construido o adaptado, y admitido solo con evidencia.

| Patrón | Qué verifica |
| --- | --- |
| [Blink](patrones/blink/) | Cambios visuales de frontend, por comparación de parpadeo. |

## Estructura

- `patrones/` — lo que ya se ganó el lugar.
- `hipotesis/` — lo que todavía no.
- `docs/disenos/` — por qué cada patrón es como es: decisiones, alternativas
  descartadas y qué se verificó de cada una.

# Diseño — Blink

- **Fecha:** 2026-08-23
- **Estado:** propuesta, pendiente de aprobación
- **Alcance:** primer patrón del repositorio

---

## 1. El marco: qué es este repositorio

Este repositorio construye, patrón por patrón y con evidencia, el sistema de
verificación que permite dirigir a un agente de IA sin leer cada línea que
escribe: oráculos que puedan contradecirlo, y convenciones que hagan que el
propio agente produzca la evidencia de su trabajo.

Las dos mitades son distintas y las dos hacen falta:

- **Oráculos que lo contradigan** — qué se construye.
- **Que el agente produzca la evidencia** — cómo se logra que revisar sea barato.
  El agente termina la tarea y deja las capturas, el reporte y el diff. La
  persona llega a revisar, no a buscar.

### El problema de fondo

Un ecosistema de agentes que revisan a otros agentes tiene un techo: todos
comparten el mismo sesgo. Dos jueces del mismo modelo, ciegos entre sí, leyendo
el mismo código, coinciden también en lo que no entienden. La confirmación
cruzada entre dos instancias del mismo criterio no es evidencia independiente:
es la misma opinión emitida dos veces.

Un oráculo es algo que puede contradecir al modelo sin pedirle permiso: un test
que falla, una captura, una consulta que devuelve una fila de más. La diferencia
entre revisión y verificación es exactamente esa.

## 2. Regla de admisión

> Un patrón entra al repositorio cuando ya resolvió un problema real en un
> proyecto real. No antes.

Cada patrón entra con tres cosas, siempre las mismas:

1. **El dolor concreto** — qué se rompió, qué se pasó por alto, qué se revisó mal.
2. **El artefacto mínimo** — lo más pequeño que haga el trabajo.
3. **La evidencia** — qué ocurrió al usarlo; qué detectó que antes se escapaba.

Si faltan las tres, la idea va a `hipotesis/`: un registro honesto de ideas que
todavía no se ganaron el lugar. Una idea puede vivir ahí indefinidamente sin que
eso sea un defecto.

La regla se aplica al propio repositorio. Escribir una convención porque suena
bien es opinión, y es precisamente lo que este repositorio existe para evitar.

## 3. Vocabulario

| Término | Definición |
| --- | --- |
| **Oráculo** | Fuente capaz de contradecir al agente sin depender de su criterio: un test, una captura, una medición, un esquema. |
| **Artefacto de evidencia** | Salida material y revisable que el agente produce al terminar una tarea, destinada a que una persona verifique en segundos. |
| **Opinión** | Juicio emitido por un modelo sobre su propio trabajo o el de otro modelo del mismo tipo. Útil, pero no es evidencia. |
| **Protocolo de entrega** | Lo que un agente debe dejar escrito al terminar, además del código. |

---

## 4. Blink: el patrón

### 4.1 Qué es

Blink es un comparador de parpadeo para cambios visuales de frontend. El agente,
al terminar una tarea, captura cada pantalla afectada antes y después del cambio,
y genera una página que alterna entre ambas imágenes en el mismo punto de scroll.

El nombre viene del *blink comparator*, el instrumento con el que se comparaban
placas fotográficas astronómicas del mismo cielo en noches distintas. Clyde
Tombaugh descubrió Plutón con uno en 1930: las estrellas quietas, un punto que
se movía.

El fundamento es perceptual, no técnico. El ojo humano detecta **movimiento**
mucho mejor que **diferencia**. Un comparador con deslizador obliga a comparar
dos imágenes; un parpadeo hace que el cambio se delate solo. Por eso Blink no
muestra las dos capturas lado a lado.

### 4.2 El dolor documentado

Existe una versión previa de este comparador, en uso real. Funciona y sirve.
Tiene dos fallas comprobadas:

1. **Cobertura silenciosa e incompleta.** En una corrida registró siete pantallas
   en móvil y solo seis en escritorio: faltaba "Catálogo" en escritorio. Nada
   avisó. El visor no sabe qué debería contener, así que no puede señalar lo que
   falta.
2. **Sin sistema de referencia compartido.** Al revisar, la persona describe en
   prosa qué pantalla tiene el problema ("la ficha de producto en móvil"). El
   agente tiene que traducir esa descripción a un archivo y un componente. Cada
   traducción es una oportunidad de que entienda otra cosa.

### 4.3 Qué queda igual

Estas decisiones de la versión previa son correctas y no se tocan:

- **Parpadeo con scroll preservado.** Al alternar se guarda y restaura
  `scrollTop`. Es lo que hace funcionar el patrón.
- **Nunca ampliar la imagen.** El ancho se calcula como
  `min(ancho_de_captura, ancho_disponible)`. Reducir se ve nítido; ampliar
  pixela.
- **Archivo único autocontenido.** Imágenes embebidas en base64. Sin
  dependencias externas ni capacidades de runtime.
- **Sin veredicto en la página.** La página se regenera completa en cada tarea:
  cualquier estado que la persona escriba ahí se pierde en la siguiente corrida.
  La revisión se comunica conversando con el agente, que es donde el contexto ya
  vive.

---

## 5. Diseño

### 5.1 Identificadores

Cada par antes/después recibe un identificador estable.

**Gramática:**

```
<pantalla>-<viewport>
```

- `pantalla`: slug en minúsculas, sin acentos, palabras separadas por guion.
  Se recomienda una sola palabra.
- `viewport`: última sección del identificador. Conjunto cerrado:
  - `d` — escritorio, 1440 px
  - `m` — móvil, 390 px

**Ejemplos:**

```
portada-d    portada-m
catalogo-d   catalogo-m
ficha-d      ficha-m
carro-d      carro-m
contacto-d   contacto-m
ayuda-d      ayuda-m
articulo-d   articulo-m
```

**Requisito central: el identificador se deriva de la identidad de la pantalla,
nunca de su posición.** Si el identificador dependiera del orden en la lista,
agregar una pantalla desplazaría a todas las demás y toda conversación previa
pasaría a señalar otra cosa. Un identificador que cambia de significado es peor
que no tener identificador.

**Anchos canónicos.** Los anchos de la tabla son fijos entre corridas. Comparar
un "antes" de 1440 px con un "después" de 1280 px invalida el parpadeo: se mueve
todo y no se distingue el cambio real del reflujo del layout.

### 5.2 El visor

**Esquema de datos.** Cada entrada del arreglo:

```js
{ id:  "ficha-m",              // identificador estable
  t:   "Ficha de producto",    // título legible
  w:   390,                    // ancho de captura en px
  ant: "<base64 webp antes>",
  des: "<base64 webp despues>" }
```

Cambios respecto del esquema anterior:

- **Se agrega `id`.**
- **Se eliminan `o` y `m`.** Eran orden y bandera de móvil; el código no los leía
  nunca. El orden lo determina la posición en el arreglo.
- **Se elimina `v`.** La etiqueta de viewport ("Escritorio" / "Móvil") se deriva
  del sufijo de `id`, para que haya una sola fuente de verdad. Un sufijo
  desconocido se muestra tal cual, de modo que un identificador mal formado sea
  visible en lugar de silencioso.
- **Los campos de imagen pasan de `a` / `d` a `ant` / `des`.** En el esquema
  anterior `d` significaba "después"; en los identificadores nuevos `-d`
  significa "escritorio". Mantener ambos sentidos para la misma letra dentro del
  mismo archivo es una fuente de error tanto para quien lo lee como para el
  agente que lo genera. Las dos claves nuevas no admiten confusión.

**Interfaz.** Sobre la existente, tres cambios:

1. **Identificador en el selector**, al principio de cada opción:
   `ficha-m · Ficha de producto · Móvil`
2. **Identificador visible en la barra superior**, junto al sello ANTES/DESPUÉS.
   Al mirar una pantalla, el código se lee sin abrir el desplegable.
3. **Contador de posición**: `3/13`. Indica si queda recorrido pendiente.

**Copiar al portapapeles.** Un clic sobre el identificador de la barra superior
lo copia. Implementación con degradación:

- Camino principal: `navigator.clipboard.writeText`.
- Si falla o no está disponible: seleccionar el texto del identificador para que
  la persona use Ctrl+C.
- Confirmación visual breve al copiar.

El clic sobre el identificador no debe alternar antes/después. La barra superior
no tiene ese comportamiento; solo el área de imagen lo tiene.

**No incluido:** navegación por hash en la URL (`#ficha-m`). Descartado por
decisión explícita.

### 5.3 Protocolo de entrega

Esta es la parte que resuelve la cobertura silenciosa, y no requiere código.

Al generar un Blink, el agente escribe un mensaje con esta forma:

```
Blink listo — <ruta o enlace>

Cambio: <una línea sobre qué se modificó>

Pares capturados (N):
  portada-d, portada-m    — <qué debería haber cambiado>
  catalogo-m              — <qué debería haber cambiado>
  ...

No capturados:
  catalogo-d              — <motivo>
```

Tres propiedades importantes:

- **El identificador viaja en las dos direcciones.** El agente nombra las
  pantallas con el mismo código que aparece en el visor. La persona responde con
  ese código. Se deja de describir y se pasa a señalar.
- **Declarar lo omitido hace visible el hueco.** El caso de "Catálogo escritorio"
  no se resuelve con más código en el visor: se resuelve porque alguien tiene que
  escribir la lista.
- **Anticipar qué debería haber cambiado convierte la revisión en verificación.**
  Sin expectativa previa no se verifica: se mira. Con ella, una pantalla que
  cambió de más también es un hallazgo.

**Condición de validez del par.** Ambas capturas deben tomarse en el mismo ancho,
desde el tope de la página y con el mismo estado de la aplicación (mismos datos,
misma sesión, mismo idioma). Un par tomado en estados distintos produce falsos
positivos que ocultan el cambio real.

### 5.4 Activación

Blink se activa nombrándolo en conversación, no ejecutando un comando.

El mecanismo es una skill en el repositorio cuya descripción declara las frases
que la disparan, del mismo modo que funciona `judgment-day`. Frases previstas:
"Blink", "pasalo por Blink", "armá el Blink", "blinkealo".

La skill contiene el protocolo completo: qué pantallas capturar, en qué anchos,
cómo construir los identificadores, cómo generar el HTML y qué escribir al
terminar. La persona dice la palabra; el agente lee el protocolo y ejecuta los
pasos sin que haya que recordárselos.

### 5.5 El capturador

La herramienta son tres archivos: el protocolo, el visor y el capturador. Sin
el tercero, la skill le dice al agente "capturá" y el agente improvisa un
método distinto cada vez, que es justamente lo que la skill existe para evitar.

**Se usa en dos fases**, porque el cambio de código ocurre entre una y otra:

```
python capturar.py antes      # sin haber tocado nada
  ... se hace el cambio ...
python capturar.py despues    # captura, emparella y arma blink.html
```

Las capturas intermedias quedan en `.blink/`, de modo que se puede cerrar la
terminal entre ambas fases. `python capturar.py limpiar` las borra.

**Las pantallas se declaran en un `blink.json`** en la raíz del proyecto:

```json
{
  "base": "http://localhost:5173",
  "pantallas": [
    { "id": "catalogo", "t": "Catalogo", "ruta": "/catalogo" },
    { "id": "producto", "t": "Ficha", "ruta": "/producto/18",
      "espera": ".product-detail" }
  ]
}
```

El `id` se declara sin sufijo de viewport y sin guiones: el capturador agrega
`-d` y `-m`, y rechaza un id con guiones porque rompería el análisis del
sufijo. `espera` es opcional, un selector CSS que debe aparecer antes de
disparar la captura; sin él, una pantalla que carga datos se captura vacía.

**Regla de captura:** siempre con el capturador headless, nunca con la visión
del agente. El capturador escribe las imágenes a disco y las embebe: no pasan
por el contexto del modelo y no cuestan tokens. Capturar mirando cuesta órdenes
de magnitud más y deja de escalar más allá de un puñado de pantallas. Los ojos
del agente sirven para confirmar que el visor quedó bien armado, no para
producir las capturas.

**Degradación:** si una pantalla aparece en la fase `despues` pero no en la
`antes` — típicamente porque se agregó a la configuración a mitad de camino —
queda fuera del visor con un aviso explícito, y el resto de los pares se arma
igual. Un par incompleto nunca produce un comparador corrupto.

**Nota técnica:** Playwright solo escribe PNG y JPEG, así que la conversión a
WebP la hace Pillow. Los mensajes del capturador se mantienen en ASCII: la
consola de Windows no muestra correctamente los acentos.

---

## 6. Estructura del repositorio

```
/
  README.md                      objetivo, regla de admisión, vocabulario
  patrones/
    blink/
      README.md                  dolor, artefacto, evidencia
      imagenes/                  material del README
      skill/                     LA HERRAMIENTA: esto es lo que se instala
        SKILL.md                 el protocolo que lee el agente
        plantilla.html           el visor
        capturar.py              el capturador headless
  hipotesis/
    README.md                    qué es esta carpeta y cómo se sale de ella
    sensores-web.md              acceso a sitios que bloquean agentes
  docs/
    disenos/
      2026-08-23-blink-diseno.md este documento
```

No hay carpeta de planes. Un plan de implementación es andamio: sostiene la
obra mientras se construye y estorba después. El diseño responde por qué el
patrón es como es y se consulta; el cómo construirlo ya está respondido por el
código.

`patrones/` contiene lo que ya se ganó el lugar. `hipotesis/` contiene lo que
todavía no. La distinción es el corazón del repositorio y por eso es visible en
el primer nivel.

Dentro de cada patrón, `skill/` es la frontera entre la herramienta y su
documentación. Lo que está adentro se copia a `~/.claude/skills/`; lo que está
afuera explica para qué sirve. Nada de material de prueba se versiona: un
patrón se descarga, no se ensaya.

---

## 7. Verificación

Blink cumple la regla de admisión por el punto 4.2: existe, está en uso y su
falla está documentada con un caso.

La versión que define este diseño se considera terminada cuando, aplicada a un
cambio real de frontend, se cumple lo siguiente:

1. Cada par muestra su identificador en el selector y en la barra superior.
2. Los identificadores son estables: repetir la corrida sobre las mismas
   pantallas produce los mismos códigos.
3. El mensaje de entrega enumera los pares capturados y los omitidos con su
   motivo.
4. Al menos un intercambio de la conversación posterior usa un identificador
   para señalar una pantalla, y el agente actúa sobre la correcta sin pedir
   aclaración.
5. El comportamiento del parpadeo y del ancho es idéntico al de la versión
   previa.

El punto 4 es el que importa. Los demás son mecánica; ese es el patrón
funcionando.

Sobre el clic para copiar: se verifica en el artifact publicado, no por
documentación. Si el camino principal falla, se deja la degradación y se
registra el resultado.

---

## 8. Fuera de alcance

- Cálculo automático de diferencias entre imágenes.
- Veredicto, comentarios o cualquier estado editable dentro de la página.
- Navegación por hash en la URL.
- Verificación de backend, protocolo general de entrega y límites del panel de
  jueces: son módulos posteriores.
- Acceso a la web mediante proxies residenciales: vive en `hipotesis/`.

---

## 9. Riesgos y puntos no verificados

| Punto | Estado |
| --- | --- |
| `navigator.clipboard` dentro del iframe del artifact | **Verificado 2026-08-23: bloqueado.** Servido desde `localhost`, un clic real copia. Dentro del iframe de un artifact publicado la escritura falla y se activa la degradación: el identificador queda seleccionado para Ctrl+C. Comprobado visualmente por el resaltado de selección, que persiste a diferencia del aviso. |
| Peso del archivo | La versión previa pesa 6,4 MB con 13 pares. Se desconoce a partir de cuántos pares deja de ser manejable. No duele hoy; se registra. |
| Colisión de slugs | Cuatro pantallas empiezan con C (Catálogo, Carro, Contacto, Centro de ayuda). Con slugs completos no hay conflicto; abreviarlos lo introduciría. |
| Disciplina del protocolo de entrega | Depende de que el agente lo cumpla en cada corrida. Si se incumple con frecuencia, hará falta un mecanismo de refuerzo. Se mide antes de construirlo. |

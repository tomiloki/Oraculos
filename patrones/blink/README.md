# Blink

Comparador de parpadeo para cambios visuales de frontend.

![El visor de Blink mostrando el catálogo de un ecommerce en el estado DESPUÉS](imagenes/visor.webp)

Arriba, un caso real. La tarea era *"compactar las tarjetas del catálogo y dejar
que los nombres largos se lean completos"*. Se cumplió. Pero mirá los botones
"Agregar": los de la primera y tercera columna quedaron más abajo que los otros.
Los nombres de dos líneas hicieron que las tarjetas midan distinto y la grilla
se desalineó. Nadie pidió eso, y sin comparar contra el estado anterior nadie lo
ve.

## El dolor

Un agente termina una tarea de frontend y dice que quedó bien. Revisar si es
cierto significa abrir la aplicación, recorrer cada pantalla, en cada ancho, y
acordarse de cómo se veía antes. En la práctica no se hace: se confía, y los
cambios de más se descubren en producción.

Una versión previa de este comparador ya estaba en uso y resolvía la mayor
parte del problema. Tenía dos fallas comprobadas:

1. **Cobertura silenciosa e incompleta.** En una corrida registró siete
   pantallas en móvil y solo seis en escritorio: faltaba una. Nada avisó. El
   visor no sabe qué debería contener, así que no puede señalar lo que falta.
2. **Sin sistema de referencia compartido.** Al revisar, la persona describía
   en prosa qué pantalla tenía el problema. El agente tenía que traducir esa
   descripción a un archivo y un componente, y cada traducción es una
   oportunidad de que entienda otra cosa.

## Qué es la herramienta

Tres archivos, en [`skill/`](skill/):

| archivo | qué hace |
| --- | --- |
| [`SKILL.md`](skill/SKILL.md) | El protocolo que lee el agente cuando se nombra Blink. |
| [`plantilla.html`](skill/plantilla.html) | El visor. Archivo único autocontenido, sin dependencias. |
| [`capturar.py`](skill/capturar.py) | Abre un navegador headless, captura y arma el visor. |

Nada más. No hay build ni paquete que publicar.

## Instalación

Copiar la carpeta a las skills del usuario, para tenerla en todos los
proyectos:

```bash
cp -r patrones/blink/skill ~/.claude/skills/blink
```

O al `.claude/skills/` de un proyecto puntual, si solo se quiere ahí.

El capturador necesita dos dependencias de Python:

```bash
pip install playwright pillow && playwright install chromium
```

## Cómo se usa

Se nombra en conversación; no es un comando. "Pasar esto por Blink", al
terminar un cambio visual. El agente lee [`SKILL.md`](skill/SKILL.md) y ejecuta
el protocolo: define el alcance, escribe `blink.json`, captura el antes, hace
el cambio, captura el después y entrega el visor con la lista de pares.

El ciclo, por dentro, son dos comandos separados por el cambio de código:

```bash
python ~/.claude/skills/blink/capturar.py antes
# ... se hace el cambio ...
python ~/.claude/skills/blink/capturar.py despues
```

Al revisar, se señala por identificador: *"el `carro-m` quedó con el precio
pegado al botón"*. El agente sabe exactamente cuál es.

Un clic sobre el identificador lo copia. Dentro de un artifact publicado el
navegador bloquea la escritura al portapapeles, así que ahí el identificador
queda seleccionado y se copia con Ctrl+C. El aviso debajo del botón indica cuál
de los dos ocurrió.

## Por qué funciona

**El parpadeo preserva el scroll.** Al alternar se guarda y restaura
`scrollTop`, así que las dos capturas se superponen en el mismo punto. El ojo
humano detecta movimiento mucho mejor que diferencia: un deslizador obliga a
comparar, un parpadeo hace que el cambio se delate solo. Es la técnica del
*blink comparator* astronómico con el que Clyde Tombaugh encontró Plutón en
1930.

Así se ve en uso, con el mismo caso del principio:

![El visor alternando entre antes y después del catálogo en escritorio](imagenes/parpadeo-catalogo.webp)

No hace falta buscar la diferencia: salta sola. En móvil, el mismo cambio de
CSS es mucho más violento, porque la columna única acumula todo el ahorro de
espacio: la página se acorta 602 píxeles contra 99 en escritorio.

![El visor alternando el mismo catálogo en móvil](imagenes/parpadeo-catalogo-movil.webp)

Ese contraste entre los dos anchos es la mitad del valor de Blink. Un cambio
que en escritorio parece prolijo puede romper en móvil, y mirando un solo ancho
no existe.

**Nunca se amplía una captura.** El ancho es
`min(ancho_de_captura, ancho_disponible)`. Reducir se ve nítido; ampliar
pixela, y una imagen pixelada inventa diferencias que no existen.

**Las capturas no pasan por el modelo.** El capturador escribe a disco y
embebe. Sacar las capturas con la visión del agente cuesta órdenes de magnitud
más en tokens y deja de escalar enseguida.

## La evidencia

**De la versión previa:** en uso real sobre un proyecto de frontend, con trece
pares en siete pantallas. Detectó regresiones visuales que la revisión por
descripción no había encontrado. Su límite quedó documentado con un caso: una
pantalla faltó y nadie lo notó, porque nada enumeraba lo que debía estar.

**De esta versión, al construirla (2026-08-23):** la verificación con capturas
sintéticas encontró dos defectos antes de que llegaran a una corrida real.

1. El marcador de datos estaba **al lado** del arreglo vacío en lugar de
   adentro, así que al inyectar los pares quedaba `const P=[{...}][];` y el
   visor no arrancaba. Con la plantilla sola nunca se hubiera notado: el error
   solo aparece con datos puestos.
2. A la plantilla le faltaba `<meta charset>`. Como archivo suelto, los acentos
   y el separador salían rotos.

Los dos son del tipo que no se ven leyendo el código y sí se ven cargando la
página.

**De esta versión, en uso:** pendiente de la primera corrida sobre un cambio
real. Se anota acá con el caso concreto: qué detectó, o qué se le escapó.

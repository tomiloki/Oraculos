---
name: blink
description: >
  Comparador de parpadeo para cambios visuales de frontend. Captura cada pantalla
  afectada antes y despues del cambio y genera un visor que alterna entre ambas
  en el mismo punto de scroll.
  Trigger: cuando el usuario dice "Blink", "pasalo por Blink", "arma el Blink",
  "blinkealo", o pide comparar el antes y el despues de un cambio visual.
---

## Cuando se usa

Al terminar cualquier tarea que modifique la apariencia de una interfaz. No se
usa para cambios que no se ven: logica, datos, tipos, configuracion.

## Por que existe

El ojo humano detecta movimiento mucho mejor que diferencia. Un comparador con
deslizador obliga a comparar dos imagenes; un parpadeo en el mismo punto de
scroll hace que el cambio se delate solo. Por eso no se muestran las dos
capturas lado a lado.

## Identificadores

Cada par antes/despues lleva un identificador estable:

    <pantalla>-<viewport>

- `pantalla`: slug en minusculas, sin acentos, palabras separadas por guion.
  Preferir una sola palabra.
- `viewport`: conjunto cerrado. `d` = escritorio 1440 px, `m` = movil 390 px.

Ejemplos: `portada-d`, `ficha-m`, `carro-d`.

**El identificador se deriva de la identidad de la pantalla, nunca de su
posicion.** Si sale del indice del arreglo, agregar una pantalla desplaza a
todas las demas y toda referencia previa pasa a señalar otra cosa.

**Los identificadores se mantienen entre corridas.** La misma pantalla lleva
siempre el mismo codigo, para que las conversaciones anteriores sigan siendo
validas.

## Protocolo

1. **Determinar el alcance.** Listar las pantallas que el cambio pudo afectar.
   Ante la duda, incluir. Una pantalla de mas cuesta una captura; una de menos
   cuesta un error que llega a produccion.

   No alcanza con la pantalla que se va a tocar: hay que incluir las que
   comparten componentes o tokens con ella. El daño colateral esta ahi.

2. **Escribir `blink.json`** en la raiz del proyecto, con el sitio ya
   levantado:

       {
         "base": "http://localhost:5173",
         "pantallas": [
           { "id": "catalogo", "t": "Catalogo", "ruta": "/catalogo" },
           { "id": "producto", "t": "Ficha", "ruta": "/producto/18",
             "espera": ".product-detail" }
         ]
       }

   El `id` no lleva guiones ni sufijo de viewport: el capturador agrega `-d` y
   `-m` solo. `espera` es opcional, un selector CSS que tiene que aparecer
   antes de disparar la captura; sirve para pantallas que cargan datos.

3. **Capturar el ANTES**, sin haber tocado nada todavia:

       python <ruta-a-la-skill>/capturar.py antes

4. **Hacer el cambio.**

5. **Capturar el DESPUES y armar el visor:**

       python <ruta-a-la-skill>/capturar.py despues

   Deja `blink.html` en el directorio actual. Las capturas intermedias quedan
   en `.blink/`, que conviene ignorar en git.

6. **Entregar** con el mensaje del formato de abajo.

## Como se captura

**Siempre con el capturador, nunca mirando las pantallas.** El capturador abre
un navegador headless, escribe las imagenes a disco y las embebe en el visor:
las imagenes no pasan por el contexto del agente y no cuestan tokens. Sacar las
capturas con la vision del agente cuesta ordenes de magnitud mas y no escala
mas alla de un puñado de pantallas.

Los ojos del agente sirven para una sola cosa acá: confirmar que el visor
quedo bien armado. No para producir las capturas.

Entre el ANTES y el DESPUES no se puede cambiar nada mas que el codigo: mismo
ancho, mismo tope de pagina, mismo estado de la aplicacion (mismos datos, misma
sesion, mismo idioma). Un par tomado en estados distintos produce falsos
positivos que tapan el cambio real. El capturador ya espera a que las fuentes
esten cargadas por ese motivo.

## Formato del mensaje de entrega

    Blink listo — <ruta o enlace>

    Cambio: <una linea sobre que se modifico>

    Pares capturados (N):
      portada-d, portada-m    — <que deberia haber cambiado>
      catalogo-m              — <que deberia haber cambiado>

    No capturados:
      catalogo-d              — <motivo>

Las tres partes son obligatorias:

- **Los identificadores viajan en las dos direcciones.** El agente nombra las
  pantallas con el mismo codigo que aparece en el visor, y la persona responde
  con ese codigo. Se deja de describir y se pasa a señalar.
- **Declarar lo omitido hace visible el hueco.** Es lo unico que evita una
  cobertura incompleta y silenciosa. Si no se omitio nada, escribir
  `No capturados: ninguno`.
- **Anticipar que deberia haber cambiado convierte mirar en verificar.** Sin
  expectativa previa no hay verificacion. Con ella, una pantalla que cambio de
  mas tambien es un hallazgo.

## Reglas duras

- Los anchos son 1440 y 390. No se eligen en el momento. Comparar un antes de
  1440 con un despues de 1280 invalida el parpadeo: se mueve todo y no se
  distingue el cambio real del reflujo del layout.
- No agregar veredicto, comentarios ni ningun estado editable a la pagina. El
  visor se regenera completo en cada corrida y ese estado se perderia. La
  revision va por conversacion.
- No modificar el comportamiento del parpadeo ni el calculo del ancho.
- Nunca ampliar una captura por encima de su tamaño real.

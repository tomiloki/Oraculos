# Sensores web

**Estado:** hipótesis. Sin caso documentado todavía.

## La idea

Un agente que sale a buscar información a internet lo hace desde una IP de
centro de datos. Muchos sitios responden 403, aplican límites de tasa o
directamente lo bloquean. Además, el contenido que depende de la región
(precios, stock, resultados de búsqueda) se ve distinto de como lo vería una
persona en otro país.

La propuesta que dio origen a esta nota es exponer una herramienta puntual que
salga por proxies residenciales con geolocalización, en lugar de enrutar todo el
tráfico. Fuente: video de Gentleman Programming sobre darle "ojos" al agente,
con un MCP de dos herramientas (`fetch_page`, `check_exit_ip`) sobre
DataImpulse.

## Por qué encaja con este repositorio

Es el mismo problema de fondo que los demás patrones, en otra forma: el agente
no puede verificar lo que no puede percibir. Un proxy residencial no es una
herramienta más, es un sensor: le da acceso a una realidad que hoy no toca.

## Por qué todavía no es un patrón

No hay un caso registrado donde este bloqueo haya costado algo concreto en un
proyecto real. Sin ese caso, escribir la convención sería exactamente lo que la
regla de admisión prohíbe.

## Qué la promovería

Un episodio anotado: qué se necesitaba leer, qué respondió el sitio, qué se hizo
en su lugar y cuánto costó. Con eso, la hipótesis pasa a `patrones/`.

## Advertencia registrada por adelantado

Si esto se implementa alguna vez: el proxy va dentro de una herramienta puntual,
nunca como variable de entorno global (`HTTP_PROXY` / `HTTPS_PROXY`). Una
variable global enruta todo el tráfico de API por el proxy: consume el plan de
datos, agrega latencia a cada token y saca el tráfico por una IP de un tercero.

# Revisión multiproveedor

**Estado:** hipótesis. El dolor está documentado; falta la evidencia de que esta
herramienta lo resuelve.

## El dolor, que sí está medido

Un panel de jueces formado por dos instancias del mismo modelo no da confirmación
independiente. Los dos leen el mismo código con el mismo entrenamiento y los
mismos puntos ciegos: cuando uno no entiende algo, el otro tampoco, y coinciden
en no verlo. El resultado es un veredicto con doble firma que vale exactamente
lo mismo que uno solo.

Esto no es teoría. Era el modo de trabajo real hasta agosto de 2026, con una
skill que lanzaba dos jueces ciegos entre sí y sintetizaba sus hallazgos por
coincidencia. La sintaxis del protocolo era buena; el supuesto de independencia
era falso.

## La idea

[Gentleman Guardian Angel](https://github.com/Gentleman-Programming/gentleman-guardian-angel)
hace revisión de código con IA de forma agnóstica al proveedor: Claude, Gemini,
Codex, OpenCode, Cursor Agent, Ollama, LM Studio, GitHub Models y otros. Corre
como hook de pre-commit sobre los archivos preparados, validándolos contra el
`AGENTS.md` del proyecto. Núcleo en Bash puro, licencia MIT.

Si los jueces son modelos **distintos**, entrenados por equipos distintos con
datos distintos, la coincidencia entre ellos empieza a significar algo. Ahí la
confirmación cruzada deja de ser la misma opinión repetida.

## Por qué todavía no es un patrón

No se probó. No hay una sola corrida sobre un proyecto real, así que no se sabe
si dos proveedores distintos encuentran cosas distintas en la práctica o si
convergen igual por otros motivos: el mismo prompt, el mismo `AGENTS.md`, la
misma forma de mirar un diff.

Esa es exactamente la pregunta que hay que responder antes de promoverlo, y no
se responde leyendo el README.

## Qué la promovería

Una corrida con dos proveedores sobre el mismo cambio, anotando:

1. Qué encontró cada uno.
2. Cuánto se superponen los hallazgos.
3. Si algún hallazgo de uno era invisible para el otro.

Si la superposición es casi total, la hipótesis se cae: cambiar de proveedor no
compra independencia. Si cada uno aporta algo que el otro no vio, sube a
`patrones/` como patrón adoptado, con el motor de un tercero y el crédito
correspondiente.

## Estado del reemplazo

La skill de dos jueces del mismo modelo se retiró del arsenal el 2026-08-24. No
se borró: está fuera de las skills activas, disponible por si hiciera falta
volver. Se retiró porque sostenerla implicaba seguir tratando como evidencia
algo que es opinión duplicada.

## Advertencia registrada por adelantado

Aunque la revisión multiproveedor funcione, sigue siendo un oráculo **de
juicio**: modelos opinando sobre código. Mejora la calidad de la opinión, no la
convierte en evidencia. No reemplaza a un test que falla ni a una captura que se
mira.

# .github de Win-Innovacion

Plantillas de issues y de PR comunes a todos los repos de la organización, y el catálogo de etiquetas.

GitHub usa estas plantillas en cualquier repo de la organización que no tenga las suyas. Si un repo tiene su propia carpeta `.github/ISSUE_TEMPLATE`, no se usa ninguna de aquí: ese repo debe llevar las mismas etiquetas en sus plantillas.

Este repo es público porque GitHub lo exige para que sus plantillas valgan en los demás. Aquí no va nada interno.

## Etiquetas

Cada issue lleva **un `tipo:`** y **al menos un `area:`** (donde el repo tenga áreas). Lo demás solo cuando toca.

| Eje | Regla | Etiquetas |
|---|---|---|
| `tipo:` | una y solo una | `fallo`, `mejora`, `deuda`, `pruebas`, `infra`, `seguridad`, `decision`, `documentacion` |
| `area:` | una o más | las de cada repo (`etiquetas/areas/<repo>.json` o las que ya tenga) |
| `capa:` | opcional | `front`, `back` |
| `estado:` | solo lo excepcional; lo normal es abierta o cerrada | `bloqueada`, `necesita-decision`, `necesita-info` |
| `prioridad:` | sin etiqueta es normal | `urgente` (para a un cliente), `alta` |
| suelta | | `good first issue` |

- `tipo:decision` es una issue cuyo resultado es una decisión. `estado:necesita-decision` es una issue de trabajo parada hasta que alguien decida.
- Para cerrar por duplicada o descartada se usa el motivo de cierre de GitHub, no una etiqueta.

## Sincronizar las etiquetas

```bash
python etiquetas/sincronizar.py --simular   # ver qué haría
python etiquetas/sincronizar.py             # todos los repos
python etiquetas/sincronizar.py sueleq      # uno
```

Renombra las antiguas (`bug`, `enhancement`, `tipo:error`...) conservando las issues que las llevan, crea las comunes y borra las de GitHub que nadie usa. Una etiqueta nueva común se añade en `etiquetas/comunes.json` y se vuelve a lanzar.

## Etiquetas solas

`.github/workflows/etiquetas-solas.yml` pone lo que las plantillas piden y se olvida: `prioridad:urgente` en un Fallo que «Bloquea a un cliente», el `tipo:` de una Tarea técnica según «Qué es», el `tipo:` de una PR según la fila «Tipo» de su tabla, y asigna a quien abre la PR las issues que cierra (`Closes #N`) si no tenían a nadie. Solo añade, nunca quita, y no crea etiquetas que el repo no tenga. Cada repo lo llama desde su `.github/workflows/etiquetas.yml`; el comentario de cabecera trae el de ejemplo. Corre en los runners ligeros, así que lo abierto por la mañana se etiqueta por la tarde.

La fila «Issue» de la plantilla de PR va con `Closes #N` en inglés: GitHub no entiende «Cierra #N», no enlaza la issue y no la cierra al fusionar.

## Identidad de los commits

`.github/workflows/identidad-commits.yml` pone en rojo un PR o una subida a `main` con commits firmados por una identidad compartida, para que cada persona trabaje con su cuenta. Las identidades van en el workflow como huella SHA-256, no en claro, porque el repo es público (una variable de la organización no llega a los repos privados en el plan gratuito). Cada repo lo llama desde su `.github/workflows/identidad.yml`; el comentario de cabecera del workflow trae el de ejemplo.

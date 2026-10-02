# Acta de la ronda 5

**Fecha:** 2026-10-02 · **Versión sometida:** informe V1.1 · repositorio en `6307e50`
**Revisores:** los tres de la ronda 3 (jurado académico, calidad de datos en Databricks,
autoría y voz), con el encargo de verificar lo corregido en la ronda 4.

## Veredicto

El jurado sube de **3,8 a 4,0 sobre 5** y mantiene el bloqueo en un solo criterio, el 5.
El revisor de Databricks pasa de *«no lo adoptaría para una cartera de fuentes»* a **sí,
con la capa de permisos declarada como pendiente**: las dos piezas mínimas de la ronda 4
—el recenso y el movimiento de estado de la cuarentena— entraron y hacen la diferencia.

## El hallazgo que importa más que los otros juntos

El revisor de autoría abrió la lista de referencias nuevas y la comprobó contra las
fuentes. Una no pasó:

> «La referencia del trabajo más próximo al suyo lleva una lista de autores que el
> repositorio del artículo no sostiene. No es un error de formato: son iniciales y un
> orden que alguien escribió sin mirar la fuente. En una tesis cuya tesis es que una
> cita bien formada pero falsa invalida el proceso que la produjo, esto es el defecto
> con el que no se puede ir a imprenta.»

Verificada contra arXiv, estaba mal. Las tres referencias de literatura añadidas en la
ronda 4 quedan corregidas contra su fuente:

| Escrito en la ronda 4 | Lo que dice la fuente |
|---|---|
| Glock, K., Dominka-Kiss, A., Fürnkranz, J., Ehrlinger, L., Hütter, M. y Wöß, W. | **Glock, A.-C., Hütter, T., Fürnkranz, J., Wöß, W., Dominka-Kiss, C. y Ehrlinger, L. (2026)** |
| Akella, P. | **Akella, A.**, EMNLP 2025 Industry Track |
| Zio, M., …, alfabetizada bajo Z | **Di Zio, M.**, …, alfabetizada bajo D |

## El hallazgo de fondo del revisor de plataforma

El recenso comparaba contra un denominador que no era el suyo. El censo original corre
sobre el corpus **limpio** y el recenso sobre la carga **cruda**, de modo que un lote con
un incidente de calidad encendía todas las reglas a la vez —justo cuando menos ruido se
quiere— y el recenso era una segunda alarma de cuarentena disfrazada de detector de
envejecimiento.

Corregido: cada regla se recensa sobre las filas que no incumplen ninguna otra. El
criterio es el que distingue una cosa de la otra: *una fila que falla solo esta regla
hace sospechar de la regla; una que falla varias hace sospechar del dato.*

## Lo demás que las correcciones de la ronda 4 habían roto

| id | Defecto | Corrección |
|---|---|---|
| **N-05** | El capítulo 4 decía dos cosas incompatibles sobre su propia contribución, separadas por cuarenta y cuatro líneas | La contribución, enunciada una sola vez |
| **N-06** | «El hueco que este trabajo midió es el mismo que el estado del arte reporta como su techo» era falso: un F1 de 0,4 no es cobertura cero | Reformulado: la diferencia está en lo que cada mecanismo recibe como entrada, que es lo que la faceta de procedencia aísla |
| **defecto 1** | El apartado de principios seguía con el orden invertido | Reordenado (y vuelto a romper: ver la ronda 6, D-3) |
| **defecto 2** | La validez externa se afirmaba dos veces de forma contradictoria | Dicha una sola vez |
| **(c)** | `remediar` fallaba en la segunda llamada: un `ALTER TABLE` en el camino caliente solo funciona la primera vez | Las columnas de remediación nacen con la tabla |
| **(a)** | `metricas` devolvía cero advertencias en silencio si recibía la carga sin validar | Falla, con el motivo |
| **(d)** | El camino nativo del *split* no lo recorría nadie fuera de una prueba | El cuaderno y la corrida real lo usan, y publican también el recenso |
| **(e)–(g)** | Claves de referencia en colisión, excepción demasiado ancha, escapado reinventado y un orden indefinido por NaN en el informe de recenso | Cerrados |

## La observación que vale más

> «El mecanismo se repite: se escribe una pieza, se afirma correcta, y la prueba que la
> cubriría no existe o corre donde el defecto no puede aparecer. Esta ronda lo encontró
> en una referencia bibliográfica, que es el último sitio donde usted lo habría buscado.»
> — revisor de autoría

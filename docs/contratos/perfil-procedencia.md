# Lenguaje de contratos de dcgov · perfil de procedencia 1.0

**Estado:** vigente desde la sesión 5 (2026-09-18) · **Decisión:** [ADR-004](../adr/ADR-004-lenguaje-de-contratos.md) · **Validación:** `dcgov validar-contrato` · **Ejemplo:** [`contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml`](../../contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml)

## Qué es

Un contrato de dcgov es un contrato **Open Data Contract Standard (ODCS) v3.1.0** válido, escrito en YAML, al que se le exige un *perfil*: cada regla de calidad ejecutable debe declarar de dónde sale y cómo se verificó antes de aceptarse.

El perfil no agrega campos al estándar. ODCS v3.1.0 rechaza campos desconocidos y prevé dos mecanismos de extensión que el perfil usa: `authoritativeDefinitions`, para referencias a fuentes autorizadas, y `customProperties`, para propiedades adicionales. Un contrato de dcgov lo lee cualquier herramienta del ecosistema ODCS, y DQX lo compila con su generador nativo.

## Por qué existe

Las herramientas actuales compilan y ejecutan reglas, pero no resuelven de dónde salen ni si son ciertas (sección 4.2 del informe). En la sesión 3, dos reglas con fuente documental resultaron falsas frente a los datos: B8, en 615 registros, y la candidata K15, en el 96 % de la muestra. El perfil convierte en requisito verificable lo que esos casos enseñaron: **la documentación propone la regla y los datos la refutan o la sostienen**.

## Estructura

### Raíz del contrato

| Campo | Requisito |
|---|---|
| `apiVersion` | `v3.1.0` |
| `customProperties[dcgovPerfil]` | `procedencia/1.0` |
| `customProperties[dcgovFuente]` | objeto con `documento` (identificación legible), `fichero` (dentro del documento) y `huella` (SHA-256 del documento citado) |

La huella fija **qué versión** del documento se citó. Si el productor publica una versión nueva del DDI, el validador detecta que el contrato cita otra y exige revisarlo.

### Cada regla ejecutable

Una regla ejecutable es un elemento de `quality` con `type: custom` y `engine: dqx`, a nivel de tabla (reglas entre campos) o de propiedad (reglas de una columna).

| Campo ODCS | Contenido en dcgov | Obligatorio |
|---|---|---|
| `id` | Identificador estable `dcgov-R###` | sí |
| `description` | La regla en lenguaje natural, tal como la defendería una persona | sí |
| `dimension` | Una dimensión del estándar: `accuracy`, `completeness`, `conformity`, `consistency`, `coverage`, `timeliness` o `uniqueness` | sí |
| `authoritativeDefinitions` | Al menos una referencia de tipo `sourceDocumentation`, con `url` al elemento citado y `description` con la **cita textual** del documento; una por definición que la regla invoca | sí |
| `customProperties[dcgovLocalizadores]` | Identificadores de las variables del documento que sustentan la regla | sí |
| `customProperties[dcgovCenso]` | Contraste con datos reales: `muestra`, `evaluables`, `violacionesNativas`, `tasa`, `umbral`, `veredicto` (`aceptada` o `revisar`) | sí |
| `customProperties[dcgovRevision]` | Decisión humana: `decision`, `revisor`, `fecha`, `justificacion` | sí |
| `customProperties[dcgovAutoria]` | `origen` (`llm` o `manual`); si es `llm`, `modelo` y `huellaEntrada` (SHA-256 del texto que recibió) | sí |
| `implementation` | La verificación en formato DQX: `name` igual al id en minúscula con guion bajo (`dcgov_r001`), `criticality` y `check` | sí |

En las reglas entre campos que usan `sql_expression`, `arguments.columns` debe listar las columnas involucradas: DQX las reporta en cada fila marcada, y la evaluación reconoce el acierto por cualquiera de ellas.

## Reglas de validez

`dcgov validar-contrato` verifica en dos capas.

**Estructural**, con JSON Schema:
1. El contrato cumple el esquema oficial de ODCS v3.1.0, incluido en el paquete con su huella.
2. Cada regla ejecutable cumple el esquema del perfil (`src/dcgov/contrato/esquemas/perfil-procedencia-1.0.json`).

**Semántica**, lo que un esquema no puede expresar:
3. Los identificadores de regla no se repiten, y `implementation.name` corresponde a su `id`.
4. Si se entrega el documento fuente, su huella coincide con `dcgovFuente.huella` y cada localizador existe en el fichero declarado.
5. La tasa del censo cuadra con sus conteos, y el censo encontró población evaluable.
6. El veredicto es `revisar` si la tasa supera el umbral, y `aceptada` si no.
7. Solo entran al contrato reglas con decisión `aceptada`, y **ninguna regla se acepta con un censo que la devuelve a revisión**. Esta es la compuerta que habría detenido a B8 en su versión original.

## Compilación y trazabilidad

DQX compila el contrato con `generate_rules_from_contract` (ADR-003). Verificado con DQX 0.16: compila las reglas explícitas con su nombre y criticidad, y agrega a su `user_metadata` el id y la versión del contrato, la tabla y la columna. **No propaga las `customProperties`.**

Por eso, antes de aplicar las reglas, dcgov las **enriquece** (`dcgov.contrato.enriquecer`): copia a `user_metadata` el id de la regla, sus localizadores y el perfil. DQX propaga `user_metadata` a cada fila marcada, así que toda detección remite a su regla y a su fuente documental. Una regla compilada que no tenga contraparte con procedencia en el contrato se rechaza: nada se ejecuta sin procedencia.

```
contrato ODCS + perfil ──► validar ──► DQX compila ──► dcgov enriquece ──► DQX aplica
                           (dcgov)     (nativo)        (procedencia)       (filas marcadas
                                                                             con su regla
                                                                             y su fuente)
```

## Ejemplo mínimo

Regla entre campos, a nivel de tabla (extracto de `ejemplo_lenguaje.odcs.yaml`):

```yaml
- id: dcgov-R002
  type: custom
  engine: dqx
  description: En un primer embarazo, los hijos nacidos vivos no pueden superar la multiplicidad del parto.
  dimension: consistency
  authoritativeDefinitions:
  - type: sourceDocumentation
    url: docs/fuentes/COL-DANE-EEVV-2023.xml#V1809
    description: Número de hijos nacidos vivos que ha tenido la madre, incluido el presente
  - type: sourceDocumentation
    url: docs/fuentes/COL-DANE-EEVV-2023.xml#V1811
    description: Número de embarazos, incluido el presente
  - type: sourceDocumentation
    url: docs/fuentes/COL-DANE-EEVV-2023.xml#V1795
    description: 'Multiplicidad del embarazo: 1 = Simple, 2 = Doble, 3 = Triple'
  customProperties:
  - property: dcgovLocalizadores
    value: [V1809, V1811, V1795]
  - property: dcgovCenso
    value: {muestra: ..., evaluables: 20674, violacionesNativas: 37, tasa: 0.00179, umbral: 0.01, veredicto: aceptada}
  - property: dcgovRevision
    value: {decision: aceptada, revisor: ..., fecha: '2026-09-18', justificacion: Reformulada tras el censo ...}
  - property: dcgovAutoria
    value: {origen: manual}
  implementation:
    name: dcgov_r002
    criticality: error
    check:
      function: sql_expression
      arguments:
        expression: NOT (n_emb = '1' AND mul_parto IN ('1', '2', '3') AND n_hijosv <> '99'
          AND TRY_CAST(n_hijosv AS INT) > TRY_CAST(mul_parto AS INT))
        columns: [n_hijosv, n_emb, mul_parto]
```

El contrato de ejemplo **no es el contrato evaluado** en el experimento. Sus reglas se tomaron de instancias ya registradas para mostrar el lenguaje; el contrato de L4 lo produce la superficie de autoría sin acceso a la taxonomía (sección 5.1.6 del informe).

## Verificaciones realizadas en la sesión 5

| Verificación | Resultado |
|---|---|
| JSON Schema oficial de ODCS v3.1.0 | válido |
| `datacontract lint` (el analizador que usa DQX) | válido |
| Generador nativo de DQX 0.16 | compila las 3 reglas explícitas; salida guardada en `tests/fixtures/` |
| Compilación local frente a DQX real | idéntica |
| Mutaciones que rompen la procedencia | las 9 variantes probadas son detectadas |

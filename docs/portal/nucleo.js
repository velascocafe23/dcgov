/* Núcleo determinista de dcgov, en el navegador.
 *
 * ESTE FICHERO ES UNA REIMPLEMENTACIÓN, Y ESO ES UN RIESGO DECLARADO. La
 * autoridad es el paquete Python de `src/dcgov/`. Lo que vive aquí es la parte
 * del proceso que un navegador puede ejecutar sin servidor, para que el taller
 * funcione sin instalar nada, y existe exactamente porque esa es la única forma
 * de que alguien use el artefacto sobre sus propios datos desde una página.
 *
 * Dos implementaciones de la misma regla divergen con el tiempo. Eso no se
 * promete que no pase: se comprueba. `tests/test_equivalencia_portal.py` corre
 * los mismos casos contra este fichero y contra el Python, y falla si una
 * respuesta difiere. Si lee esto porque esa prueba falló, la que tiene razón es
 * la de Python.
 *
 * Lo que NO está aquí, y no por olvido: la inducción de reglas desde los datos.
 * dcgov no la hace. Un generador que mira solo los datos ya existe (el
 * perfilador, la línea base L1 del experimento) y cubre once de treinta y un
 * tipos de fallo sin alcanzar ni una relación entre campos. Una regla entra
 * cuando cita el documento, sobrevive al censo y alguien la firma.
 */

(function (raiz) {
  "use strict";

  // ---------------------------------------------------------------- texto

  /* Minúsculas, sin acentos y sin puntuación, para comparar citas con el
   * documento. Una cita no deja de serlo porque el modelo haya cambiado una
   * tilde o una coma; deja de serlo cuando afirma algo que el documento no dice.
   *
   * Espejo de `_normalizar` en src/dcgov/autoria/propuesta.py. */
  function normalizar(texto) {
    const plano = String(texto == null ? "" : texto)
      .toLowerCase()
      .normalize("NFKD")
      .replace(/[\u0300-\u036f]/g, "");
    // \w de Python con str es Unicode: letras, dígitos y _ de cualquier alfabeto.
    return plano.replace(/[^\p{L}\p{N}_\s]/gu, " ").split(/\s+/).filter(Boolean).join(" ");
  }

  function texto(valor) {
    return String(valor == null ? "" : valor).split(/\s+/).filter(Boolean).join(" ");
  }

  /* La cita aparece en el documento, con tolerancia de formato pero no de
   * contenido. Se admite que el modelo una fragmentos de una misma definición
   * con un separador propio, de modo que cada fragmento se busca por separado.
   *
   * El umbral de ocho caracteres normalizados descarta los fragmentos que no
   * dicen nada ("de", "y 1") y que harían pasar cualquier cita. */
  function citaEnDocumento(cita, documento) {
    const plano = normalizar(documento);
    const fragmentos = String(cita)
      .split(/[:;.,]|\s[-–]\s/)
      .filter((f) => normalizar(f).length >= 8);
    const partes = fragmentos.length ? fragmentos : [String(cita)];
    return partes.every((parte) => plano.includes(normalizar(parte)));
  }

  function escaparRegex(s) {
    return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  /* Columnas que la expresión menciona fuera de los literales de cadena. Los
   * motores SQL resuelven identificadores sin distinguir mayúsculas, así que la
   * búsqueda tampoco distingue; lo que va entre comillas simples es un valor. */
  function columnasUsadas(expresion, columnas) {
    const sinLiterales = String(expresion).replace(/'[^']*'/g, "''");
    return columnas.filter((c) => new RegExp(`\\b${escaparRegex(c)}\\b`, "i").test(sinLiterales));
  }

  // -------------------------------------------------------- forma de la regla

  const DIMENSIONES = [
    "accuracy", "completeness", "conformity", "consistency",
    "coverage", "timeliness", "uniqueness",
  ];

  /* Una expresión es una condición sobre la fila, no una consulta. Lo que
   * aparece aquí abre la puerta a leer otras tablas o a tener efectos, y una
   * regla de calidad no hace ninguna de las dos cosas.
   *
   * Las dos expresiones son copia literal de `_PROHIBIDO` y `_CAST_DESNUDO` en
   * src/dcgov/autoria/propuesta.py, y hay que copiarlas y no mejorarlas. La
   * versión anterior añadía `from` y `join` por su cuenta: sonaba razonable, y
   * convertía al portal en un juez más severo que el artefacto que documenta.
   * Una propuesta rechazada aquí y admitida allí, o al contrario, deja de ser
   * una demostración del artefacto para ser otra cosa parecida. */
  const PROHIBIDO = /\b(select|insert|update|delete|drop|create|alter|merge|grant|revoke|copy|truncate|call|describe|show|use|set)\b|;|--|\/\*/i;
  const CAST_DESNUDO = /(?<!try_)\bcast\s*\(|::\s*\w|\b(?:int|bigint|smallint|tinyint|double|float|decimal|numeric)\s*\(/i;

  /* Por qué se descarta una propuesta, o null si pasa el filtro de forma.
   *
   * Es el primer filtro del proceso y no juzga si la regla es cierta (eso lo
   * hace el censo), sino que esté bien formada, que sea ejecutable sin efectos
   * y, por encima de todo, que su procedencia sea real.
   *
   * Espejo de `_validar` en src/dcgov/autoria/propuesta.py. */
  function validar(p, columnas, localizadores, documento) {
    documento = documento || "";
    const cols = columnas.slice();
    const locs = localizadores.slice();
    const citas = p.citas || [];
    const declaradas = p.columnas || [];

    if (!p.expresion) return "sin expresión ejecutable";
    if (PROHIBIDO.test(p.expresion)) return "la expresión no es una condición sobre la fila";
    if (CAST_DESNUDO.test(p.expresion)) {
      return "la expresión convierte tipos sin TRY_CAST: con el modo ANSI un valor no convertible tumba la carga";
    }
    if (texto(p.descripcion).length < 20) return "sin descripción en lenguaje natural";
    if (!DIMENSIONES.includes(p.dimension)) return `dimensión '${p.dimension}' fuera del estándar`;
    if (!citas.length) return "sin cita del documento fuente";

    const faltan = declaradas.filter((c) => !cols.includes(c));
    if (faltan.length || !declaradas.length) {
      return `columnas inexistentes: ${faltan.join(", ") || "(ninguna declarada)"}`;
    }
    /* Los localizadores SE DERIVAN de las citas, no se leen de un campo aparte.
     * En Python son una propiedad calculada de `Propuesta`, de modo que una
     * propuesta no puede declarar que sustenta V29 y citar otra cosa. Mientras
     * esto leía `p.localizadores`, una propuesta sin ese campo pasaba la
     * comprobación de procedencia sin que nadie la comprobara: la prueba de
     * equivalencia lo encontró con un localizador inventado que el portal
     * aceptaba y el artefacto rechazaba. */
    const usados = citas.map((c) => texto(c.localizador));
    const invalidos = usados.filter((l) => !locs.includes(l));
    if (invalidos.length) return `localizadores inexistentes en el documento: ${invalidos.join(", ")}`;
    if (citas.some((c) => texto(c.texto).length < 10)) return "cita sin texto del documento";
    if (new Set(usados).size < declaradas.length) {
      return `la regla relaciona ${declaradas.length} columnas y cita ${new Set(usados).size} variables: cada una necesita su sustento`;
    }
    if (documento) {
      const inventada = citas.find((c) => !citaEnDocumento(c.texto, documento));
      if (inventada) {
        return `cita que no aparece en el documento: '${String(inventada.texto).slice(0, 80)}'`;
      }
    }
    const sinDeclarar = columnasUsadas(p.expresion, cols).filter((c) => !declaradas.includes(c));
    if (sinDeclarar.length) {
      return `la expresión usa columnas no declaradas: ${sinDeclarar.sort().join(", ")}`;
    }
    if (esVacua(p.expresion)) return "la expresión se cumple en toda fila (X o no X): no afirma nada";
    return null;
  }

  /* Espejo de `expresion_normalizada` y `es_vacua` en propuesta.py (Enmienda 4). */
  function expresionNormalizada(expresion) {
    let e = String(expresion || "").toLowerCase().split(/\s+/).filter(Boolean).join(" ");
    e = e.replace(/\s*([=<>!(),])\s*/g, "$1").replace(/"/g, "");
    while (e.startsWith("(") && e.endsWith(")") && balanceada(e.slice(1, -1))) e = e.slice(1, -1);
    return e;
  }

  function balanceada(e) {
    let n = 0;
    for (const c of e) {
      if (c === "(") n++;
      else if (c === ")") { n--; if (n < 0) return false; }
    }
    return n === 0;
  }

  function esVacua(expresion) {
    const e = expresionNormalizada(expresion);
    const partes = e.split(/\bor\b/).map((x) => x.trim());
    if (partes.length < 2) return false;
    const vistos = new Set();
    for (let parte of partes) {
      parte = parte.replace(/^[()]+|[()]+$/g, "");
      let m = parte.match(/^(\w+) is (not )?null$/);
      if (m) {
        const noNulo = Boolean(m[2]);
        if (vistos.has(`${m[1]}|null|${!noNulo}`)) return true;
        vistos.add(`${m[1]}|null|${noNulo}`);
        continue;
      }
      m = parte.match(/^\s*(\w+)\s*(=|!=|<>)\s*('[^']*'|\w+)\s*$/);
      if (m) {
        const igual = m[2] === "=";
        if (vistos.has(`${m[1]}|${m[3]}|${!igual}`)) return true;
        vistos.add(`${m[1]}|${m[3]}|${igual}`);
      }
    }
    return false;
  }

  // ------------------------------------------------------------------- datos

  /* Lectura de un CSV con comillas. No usa una librería porque lo que hace
   * falta es esto: separar campos respetando las comillas dobles y el escape
   * por duplicación, que es lo que produce cualquier exportador. */
  function leerCsv(texto, separador) {
    const sep = separador || detectarSeparador(texto);
    const filas = [];
    let campo = "", fila = [], dentro = false;
    for (let i = 0; i < texto.length; i++) {
      const c = texto[i];
      if (dentro) {
        if (c === '"') {
          if (texto[i + 1] === '"') { campo += '"'; i++; } else { dentro = false; }
        } else campo += c;
      } else if (c === '"') dentro = true;
      else if (c === sep) { fila.push(campo); campo = ""; }
      else if (c === "\n") { fila.push(campo); filas.push(fila); fila = []; campo = ""; }
      else if (c !== "\r") campo += c;
    }
    if (campo.length || fila.length) { fila.push(campo); filas.push(fila); }
    if (!filas.length) return { columnas: [], registros: [] };
    const columnas = filas[0].map((c) => c.trim());
    const registros = filas.slice(1)
      .filter((f) => f.some((v) => String(v).trim() !== ""))
      .map((f) => Object.fromEntries(columnas.map((c, i) => [c, f[i] === undefined ? "" : f[i]])));
    return { columnas, registros };
  }

  function detectarSeparador(texto) {
    const linea = texto.split("\n", 1)[0] || "";
    const cuenta = (s) => (linea.match(new RegExp(escaparRegex(s), "g")) || []).length;
    return [";", "\t", ","].reduce((a, b) => (cuenta(b) > cuenta(a) ? b : a), ",");
  }

  /* El perfil de una columna: lo que el esqueleto del contrato puede declarar
   * sin afirmar ninguna regla. Tipo observado, nulos y cardinalidad. */
  function perfilar(columnas, registros) {
    return columnas.map((nombre) => {
      const valores = registros.map((r) => String(r[nombre] == null ? "" : r[nombre]).trim());
      const llenos = valores.filter((v) => v !== "");
      const distintos = new Set(llenos);
      const numerico = llenos.length > 0 && llenos.every((v) => /^-?\d+([.,]\d+)?$/.test(v));
      return {
        nombre,
        tipo: numerico ? "number" : "string",
        nulos: valores.length - llenos.length,
        total: valores.length,
        distintos: distintos.size,
        ejemplos: Array.from(distintos).slice(0, 5),
      };
    });
  }

  // ------------------------------------------------------------------- censo

  /* Evaluador de las expresiones que el taller admite.
   *
   * NO es un intérprete de SQL y no pretende serlo. Admite comparaciones entre
   * una columna y un literal o entre dos columnas, pertenencia a una lista,
   * nulidad, y conjunciones y disyunciones de lo anterior. Lo que no entiende
   * lo dice, y una regla que no se puede evaluar NO se da por cumplida: queda
   * sin censar y no entra al contrato. Dar por buena una regla que no se pudo
   * comprobar es el defecto que el censo existe para impedir. */
  const COMPARADORES = {
    "<=": (a, b) => a <= b, ">=": (a, b) => a >= b, "<>": (a, b) => a !== b,
    "!=": (a, b) => a !== b, "=": (a, b) => a === b, "<": (a, b) => a < b, ">": (a, b) => a > b,
  };

  function valorDe(ficha, fila) {
    const crudo = ficha.trim();
    if (/^'.*'$/s.test(crudo)) return crudo.slice(1, -1);
    if (/^-?\d+([.]\d+)?$/.test(crudo)) return Number(crudo);
    const col = Object.keys(fila).find((c) => c.toLowerCase() === crudo.toLowerCase());
    if (col === undefined) return { desconocido: crudo };
    const v = String(fila[col] == null ? "" : fila[col]).trim();
    if (v === "") return null;
    return /^-?\d+([.]\d+)?$/.test(v) ? Number(v) : v;
  }

  function evaluarAtomo(expr, fila) {
    const e = expr.trim().replace(/^\((.*)\)$/s, "$1").trim();
    let m = e.match(/^(.+?)\s+is\s+(not\s+)?null$/i);
    if (m) { const v = valorDe(m[1], fila); const nulo = v === null; return m[2] ? !nulo : nulo; }
    m = e.match(/^(.+?)\s+(not\s+)?in\s*\((.+)\)$/i);
    if (m) {
      const v = valorDe(m[1], fila);
      if (v === null || (v && v.desconocido !== undefined)) return null;
      const lista = m[3].split(",").map((x) => valorDe(x, fila));
      const dentro = lista.some((x) => String(x) === String(v));
      return m[2] ? !dentro : dentro;
    }
    m = e.match(/^(.+?)\s*(<=|>=|<>|!=|=|<|>)\s*(.+)$/);
    if (m) {
      const a = valorDe(m[1], fila), b = valorDe(m[3], fila);
      if (a === null || b === null) return null;                 // tres valores, como DQX
      if ((a && a.desconocido !== undefined) || (b && b.desconocido !== undefined)) return undefined;
      return COMPARADORES[m[2]](a, b);
    }
    return undefined;                                            // no se supo leer
  }

  function evaluar(expresion, fila) {
    const partes = String(expresion).split(/\s+and\s+/i);
    let resultado = true;
    for (const parte of partes) {
      const trozos = parte.split(/\s+or\s+/i);
      let alguno = false, nulo = false;
      for (const t of trozos) {
        const v = evaluarAtomo(t, fila);
        if (v === undefined) return undefined;
        if (v === null) nulo = true; else if (v) alguno = true;
      }
      if (!alguno) { if (nulo) resultado = resultado === true ? null : resultado; else return false; }
    }
    return resultado;
  }

  const UMBRAL_CENSO = 0.01;
  const COBERTURA_MINIMA_CENSO = 0.5;

  function porcentaje(x, decimales) {
    return (x * 100).toFixed(decimales === undefined ? 1 : decimales) + "%";
  }

  /* El veredicto que corresponde a un censo, y el motivo.
   *
   * Espejo de `veredicto_de_censo` en src/dcgov/contrato/perfil.py, y la parte
   * del núcleo donde una divergencia tiene la peor consecuencia posible: el
   * validador del contrato VUELVE A CALCULAR este veredicto al admitirlo. Si el
   * taller declarase aceptable una regla que el validador devuelve a revisión,
   * el portal entregaría al visitante un contrato que no pasa `dcgov
   * validar-contrato`, es decir una demostración del artefacto que el artefacto
   * rechaza. Por eso aquí no hay vocabulario propio -nada de «limpia» ni «con
   * nativas»-: los dos veredictos son los dos de allí, y la cobertura se
   * comprueba igual. La versión anterior no la comprobaba, y una regla que
   * decide sobre el 2 % del corpus pasaba el taller y no el validador. */
  function veredictoDeCenso(censo) {
    const evaluables = censo.evaluables || 0;
    if (!evaluables) return ["revisar", "sin registros evaluables"];
    const cobertura = censo.coberturaEvaluable;
    const minima = censo.coberturaMinima === undefined ? COBERTURA_MINIMA_CENSO : censo.coberturaMinima;
    if (cobertura !== null && cobertura !== undefined && cobertura < minima) {
      return ["revisar", `decide sobre el ${porcentaje(cobertura, 1)} del corpus; el resto pasaría sin ser mirado`];
    }
    const tasa = (censo.violacionesNativas || 0) / evaluables;
    const umbral = censo.umbral === undefined ? UMBRAL_CENSO : censo.umbral;
    if (tasa > umbral) return ["revisar", `viola el ${porcentaje(tasa, 2)} de los registros oficiales`];
    return ["aceptada", ""];
  }

  /* El censo: cada regla contra los datos sin intervenir, antes de que entre al
   * contrato. Lo que los datos refuten vuelve a revisión, venga de donde venga.
   * Es una compuerta y no un informe.
   *
   * Devuelve el mismo diccionario que `censar` en src/dcgov/autoria/censo.py,
   * con los mismos nombres de campo, porque es el que va al contrato. */
  function censar(regla, registros, umbral, coberturaMinima) {
    const limite = umbral === undefined ? UMBRAL_CENSO : umbral;
    const minima = coberturaMinima === undefined ? COBERTURA_MINIMA_CENSO : coberturaMinima;
    let filas = 0, evaluables = 0, violaciones = 0, ilegibles = 0;
    const muestras = [];
    for (const fila of registros) {
      filas++;
      const v = evaluar(regla.expresion, fila);
      if (v === undefined) { ilegibles++; continue; }
      if (v === null) continue;                                  // no evaluable
      evaluables++;
      if (!v) {
        violaciones++;
        if (muestras.length < 5) muestras.push(fila);
      }
    }
    /* Una expresión que el taller no sabe leer no se da por cumplida. El motor
     * de Python delega en Spark y lo que Spark rechaza se descarta con su
     * motivo; aquí el intérprete es más pobre que Spark, de modo que lo que no
     * entiende se declara ilegible en vez de suponerle un valor. Dar por buena
     * una regla que no se pudo comprobar es el defecto que el censo existe para
     * impedir. */
    if (ilegibles) {
      return {
        filas, evaluables, violaciones: 0, violacionesNativas: 0, tasa: null, muestras: [],
        veredicto: "ilegible",
        motivo: "el taller no supo evaluar la expresión, de modo que la regla no se censó y no entra",
      };
    }
    const tasa = evaluables ? redondear(violaciones / evaluables, 6) : 0.0;
    const cobertura = filas ? redondear(evaluables / filas, 6) : 0.0;
    const censo = {
      filas,
      evaluables,
      noEvaluables: filas - evaluables,
      coberturaEvaluable: cobertura,
      coberturaMinima: minima,
      violacionesNativas: violaciones,
      tasa,
      umbral: limite,
      muestras,
    };
    const [veredicto, motivo] = veredictoDeCenso(censo);
    censo.veredicto = veredicto;
    censo.motivo = motivo;
    /* `violaciones` queda como alias de `violacionesNativas` para la interfaz,
     * que lo lee con ese nombre; el contrato se escribe con el nombre de ODCS. */
    censo.violaciones = violaciones;
    return censo;
  }

  function redondear(x, decimales) {
    const f = Math.pow(10, decimales);
    return Math.round(x * f) / f;
  }

  // ---------------------------------------------------------------- contrato

  /* La huella del documento fuente: SHA-256 de sus bytes, en hexadecimal.
   *
   * Tiene que ser esta y no otra. `dcgov validar-contrato --ddi <fichero>`
   * recalcula `hashlib.sha256(ruta.read_bytes()).hexdigest()` y compara: si no
   * coincide, declara que el contrato cita otra versión del documento. La
   * versión anterior de este fichero usaba un FNV-1a de 64 bits sobre el texto
   * -dieciséis caracteres en vez de sesenta y cuatro-, de modo que el contrato
   * que el portal entregaba no superaba esa comprobación, que es justamente la
   * que sostiene la procedencia. Una huella rápida no sirve aquí: la huella es
   * la prueba de qué documento se citó.
   *
   * Es asíncrona porque SubtleCrypto lo es, y SubtleCrypto porque está en el
   * navegador y en Node sin dependencias. */
  async function huella(bytes) {
    const datos = bytes instanceof Uint8Array ? bytes : new TextEncoder().encode(String(bytes));
    const cripto = (typeof globalThis !== "undefined" && globalThis.crypto) || null;
    if (!cripto || !cripto.subtle) {
      throw new Error("sin SubtleCrypto no se puede calcular la huella del documento, y sin huella el contrato no acredita qué documento citó");
    }
    const resumen = await cripto.subtle.digest("SHA-256", datos);
    return Array.from(new Uint8Array(resumen)).map((b) => b.toString(16).padStart(2, "0")).join("");
  }

  const PERFIL = "procedencia/1.0";

  /* El contrato ODCS v3.1.0 con el perfil de procedencia 1.0.
   *
   * El perfil no agrega campos al estándar: usa `id`, `authoritativeDefinitions`
   * y `customProperties`, que ODCS ya define. Un contrato de dcgov es un
   * contrato ODCS válido.
   *
   * Espejo de `publicar` en src/dcgov/autoria/revision.py, y la forma la fija
   * src/dcgov/contrato/esquemas/perfil-procedencia-1.0.json. La versión anterior
   * de esta función se inventó los nombres: `dcgov.perfil` en vez de
   * `dcgovPerfil`, `procedencia-1.0` en vez de `procedencia/1.0`,
   * `businessDefinition` en vez de `sourceDocumentation`, y ningún `dcgovCenso`
   * ni `dcgovRevision`. El contrato salía con buena pinta y `dcgov
   * validar-contrato` lo rechazaba en la primera línea: el portal entregaba al
   * visitante un contrato que el artefacto que demuestra no admite. Lo que se
   * escribe aquí no se elige, se copia. */
  function contrato(fuente, perfil, reglas, doc, revisor) {
    const columnas = perfil.map((c) => c.nombre);
    const propiedades = [fuente.clave || "row_id", ...columnas.filter((n) => n !== (fuente.clave || "row_id"))]
      .map((nombre) => ({
        name: nombre,
        logicalType: "string",
        physicalType: "STRING",
        required: false,
      }));

    /* Una regla de una columna va colgada de esa columna; una que relaciona dos
     * o más va al nivel de la tabla. Lo mismo que hace `publicar`, y no es
     * cosmético: es lo que distingue a este trabajo de un perfilador. */
    const deTabla = [];
    const porColumna = {};
    reglas.forEach((r, i) => {
      const regla = reglaOdcs(r, i + 1, doc, revisor);
      const cols = r.columnas || [];
      if (cols.length === 1) {
        (porColumna[cols[0]] = porColumna[cols[0]] || []).push(regla);
      } else {
        deTabla.push(regla);
      }
    });
    for (const prop of propiedades) {
      if (porColumna[prop.name]) prop.quality = porColumna[prop.name];
    }

    const esquema = {
      name: fuente.tabla || fuente.nombre,
      physicalType: "table",
      description: `Datos entregados por quien usa el portal. Reglas producidas en el taller de ${fuente.nombre}, con procedencia documental.`,
    };
    if (deTabla.length) esquema.quality = deTabla;
    esquema.properties = propiedades;

    return {
      apiVersion: "v3.1.0",
      kind: "DataContract",
      id: `urn:dcgov:portal:${fuente.nombre}`,
      name: fuente.nombre,
      version: "0.1.0",
      status: "draft",
      description: {
        purpose: `Contrato de calidad para ${fuente.nombre}, con procedencia documental.`,
      },
      customProperties: [
        { property: "dcgovPerfil", value: PERFIL },
        {
          property: "dcgovFuente",
          value: { documento: doc.nombre, fichero: doc.fichero || doc.nombre, huella: doc.huella },
        },
      ],
      schema: [esquema],
    };
  }

  /* Una regla con su procedencia completa. Espejo de `construir_regla` en
   * src/dcgov/contrato/perfil.py. */
  function reglaOdcs(r, n, doc, revisor) {
    const num = String(n).padStart(3, "0");
    const rid = `dcgov-R${num}`;
    const base = `${doc.nombre}#`;
    const censo = r.censo || {};
    return {
      id: rid,
      type: "custom",
      engine: "dqx",
      description: r.descripcion,
      dimension: r.dimension,
      authoritativeDefinitions: (r.citas || []).map((c) => ({
        type: "sourceDocumentation",
        url: base + c.localizador,
        description: c.texto,
      })),
      customProperties: [
        { property: "dcgovLocalizadores", value: (r.citas || []).map((c) => c.localizador) },
        {
          property: "dcgovCenso",
          value: {
            muestra: censo.muestra || `${censo.filas || 0} registros entregados en el portal`,
            filas: censo.filas,
            evaluables: censo.evaluables,
            noEvaluables: censo.noEvaluables,
            coberturaEvaluable: censo.coberturaEvaluable,
            coberturaMinima: censo.coberturaMinima,
            violacionesNativas: censo.violacionesNativas,
            tasa: censo.tasa,
            umbral: censo.umbral,
            veredicto: censo.veredicto,
            motivo: censo.motivo || "",
          },
        },
        {
          property: "dcgovRevision",
          value: {
            decision: "aceptada",
            revisor: revisor || "quien usa el portal",
            fecha: new Date().toISOString().slice(0, 10),
            justificacion: r.justificacion
              || "aceptada en el taller del portal tras pasar la compuerta de citas y el censo sobre los datos entregados",
          },
        },
        {
          property: "dcgovAutoria",
          value: r.autoria || { origen: "manual" },
        },
      ],
      implementation: {
        name: `dcgov_r${num}`,
        criticality: r.criticidad || "error",
        check: {
          function: "sql_expression",
          arguments: { expression: r.expresion, columns: r.columnas || [] },
        },
      },
    };
  }

  /* Lo que el esqueleto NO tiene todavía. El armazón no valida, y es lo
   * correcto: un contrato que no afirma nada no protege nada, y dejarlo pasar
   * permitiría que una fuente figurara como gobernada por estar declarada. */
  function reproches(fuente, perfil, reglas) {
    const lista = [];
    if (!reglas.length) {
      lista.push("el contrato no tiene ninguna regla ejecutable: no afirma nada y por tanto no protege nada");
    }
    if (!fuente.clave) lista.push("sin clave de fila: una cuarentena cuya clave no identifica nada no se puede remediar");
    const cubiertas = new Set(reglas.flatMap((r) => r.columnas || []));
    const sin = perfil.map((c) => c.nombre).filter((n) => !cubiertas.has(n));
    if (sin.length) lista.push(`${sin.length} de ${perfil.length} columnas sin ninguna regla: ${sin.slice(0, 8).join(", ")}${sin.length > 8 ? "…" : ""}`);
    const multi = reglas.filter((r) => (r.columnas || []).length > 1).length;
    if (!multi) lista.push("ninguna regla relaciona dos o más columnas, que es justo lo que un perfilador de datos no puede proponer");
    return lista;
  }

  const api = {
    normalizar, texto, citaEnDocumento, columnasUsadas, validar, DIMENSIONES, esVacua, expresionNormalizada,
    leerCsv, detectarSeparador, perfilar, evaluar, censar, veredictoDeCenso,
    contrato, reglaOdcs, reproches, huella, PERFIL,
    UMBRAL_CENSO, COBERTURA_MINIMA_CENSO,
  };
  if (typeof module === "object" && module.exports) module.exports = api;
  else raiz.dcgov = api;
})(typeof globalThis !== "undefined" ? globalThis : this);

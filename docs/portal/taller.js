/* El taller del portal: la interfaz que deja a cualquiera correr el artefacto
 * sobre sus propios datos, sin instalar nada.
 *
 * TODA LA LÓGICA QUE DECIDE ALGO ESTÁ EN nucleo.js, y no aquí. Este fichero
 * pinta, lee lo que el visitante entrega y llama al núcleo; si una regla pasa o
 * no pasa, lo dice el núcleo, que es el que la prueba de equivalencia compara
 * contra `src/dcgov/`. La separación no es de aseo: una comprobación escrita en
 * este fichero no la cubre ninguna prueba, y por tanto no vale como
 * demostración de nada.
 *
 * LO QUE EL TALLER NO ES. No es el artefacto: el evaluador de expresiones de
 * `nucleo.js` es mucho más pobre que Spark, el censo corre sobre lo que el
 * visitante sube y no sobre un corpus oficial, y el contrato que sale de aquí
 * es un borrador. Lo que el taller demuestra es la cadena -documento, cita,
 * censo, contrato- y las compuertas que la cierran. Eso es lo que la tesis
 * sostiene, y es comprobable aquí en un navegador.
 */
(function () {
  "use strict";

  const n = window.dcgov;
  const $ = (s, raiz) => (raiz || document).querySelector(s);
  const $$ = (s, raiz) => Array.from((raiz || document).querySelectorAll(s));

  /* El estado del taller. Un objeto y no un marco de trabajo: lo que hay que
   * recordar son cuatro cosas y se ven todas de un vistazo. */
  const E = {
    datos: null,          // {nombre, columnas, registros, perfil}
    clave: "",
    doc: null,            // {nombre, texto, huella, localizadores}
    reglas: [],           // propuestas admitidas, con su censo
    rechazos: [],         // {propuesta, motivo} de las que no entraron
    contrato: null,
  };

  function escapar(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function aviso(donde, texto, clase) {
    const caja = $(donde);
    if (!caja) return;
    caja.className = "nota" + (clase ? " " + clase : "");
    caja.textContent = texto;
  }

  function pct(x) { return x == null ? "—" : (x * 100).toFixed(1) + " %"; }

  // ------------------------------------------------------------ paso 1: datos

  async function tomarCsv(fichero) {
    const texto = await fichero.text();
    ponerDatos(fichero.name, texto);
  }

  function ponerDatos(nombre, texto) {
    const { columnas, registros } = n.leerCsv(texto);
    if (!columnas.length || !registros.length) {
      aviso("#aviso-datos", "El fichero no trae ni una fila con datos. ¿Es un CSV con cabecera?", "mal");
      return;
    }
    E.datos = { nombre, columnas, registros, perfil: n.perfilar(columnas, registros) };
    E.clave = columnas.find((c) => /^(row_?id|id)$/i.test(c)) || "";
    E.reglas = []; E.rechazos = []; E.contrato = null;
    pintarPerfil();
    pintarReglas();
    pintarContrato();
    aviso("#aviso-datos", `${registros.length.toLocaleString("es-CO")} filas y ${columnas.length} columnas, leídas en su navegador y en ningún otro sitio.`, "bien");
    $("#taller").dataset.con = "datos";
  }

  function pintarPerfil() {
    const caja = $("#perfil");
    if (!E.datos) { caja.innerHTML = ""; return; }
    const filas = E.datos.perfil.map((c) => `
      <tr>
        <td><span class="linea">${escapar(c.nombre)}</span></td>
        <td>${c.tipo === "number" ? "numérica" : "texto"}</td>
        <td class="num">${c.nulos.toLocaleString("es-CO")}</td>
        <td class="num">${c.distintos.toLocaleString("es-CO")}</td>
        <td class="ejemplos">${c.ejemplos.map((e) => `<code>${escapar(e)}</code>`).join(" ")}</td>
      </tr>`).join("");
    caja.innerHTML = `
      <div class="tabla-caja">
        <table>
          <thead><tr><th>Columna</th><th>Tipo observado</th><th class="num">Vacíos</th><th class="num">Distintos</th><th>Valores</th></tr></thead>
          <tbody>${filas}</tbody>
        </table>
      </div>
      <p class="nota-tabla">Esto es todo lo que se puede decir de los datos sin consultar la documentación: tipo observado, vacíos y cardinalidad. Ninguna de estas cinco columnas es una regla, y es justo el límite que el trabajo señala en los perfiladores de datos.</p>
      <label class="campo"><span class="rotulo">Clave de fila</span>
        <select id="clave">
          <option value="">(ninguna: la cuarentena no sabría a qué registro remite)</option>
          ${E.datos.columnas.map((c) => `<option value="${escapar(c)}"${c === E.clave ? " selected" : ""}>${escapar(c)}</option>`).join("")}
        </select>
      </label>`;
    const sel = $("#clave");
    if (sel) sel.addEventListener("change", (ev) => { E.clave = ev.target.value; pintarContrato(); });
  }

  // -------------------------------------------------------- paso 2: documento

  /* Candidatos a localizador en el texto entregado.
   *
   * Un localizador es el ancla con que la regla remite a la definición que la
   * sostiene. En el experimento de la tesis los da el DDI del DANE; aquí los
   * propone esta función y LOS CONFIRMA EL VISITANTE, porque adivinar el ancla
   * de un documento ajeno y darla por buena sería inventar procedencia, que es
   * exactamente lo que el trabajo trata de impedir. */
  function localizadoresCandidatos(texto) {
    const vistos = new Map();
    const patrones = [
      // El documento que deja `experiments/adopcion/preparar.py`: un apartado por campo, «## C<n> · campo».
      /^\s*#{1,6}\s*(C)(\d{1,3})\b/gm,
      /\bVariable\s+(\d{1,3})\b/gi,
      /\b([VP])\s?-?(\d{1,3})\b/g,
      /^\s*(\d{1,2}(?:\.\d{1,2}){0,2})\s+[A-ZÁÉÍÓÚÑ]/gm,
    ];
    for (const re of patrones) {
      let m;
      while ((m = re.exec(texto)) !== null) {
        const id = m[2] === undefined ? "V" + m[1] : (m[1] + m[2]).toUpperCase();
        if (!vistos.has(id)) vistos.set(id, true);
        if (vistos.size > 400) break;
      }
    }
    return Array.from(vistos.keys());
  }

  async function ponerDocumento(nombre, texto, bytes) {
    const huella = await n.huella(bytes || texto);
    E.doc = { nombre, texto, huella, localizadores: localizadoresCandidatos(texto) };
    E.reglas = []; E.rechazos = []; E.contrato = null;
    pintarDocumento();
    pintarReglas();
    pintarContrato();
  }

  function pintarDocumento() {
    const caja = $("#documento-leido");
    if (!E.doc) { caja.innerHTML = ""; return; }
    caja.innerHTML = `
      <dl class="ficha-doc">
        <div><dt class="rotulo">Fichero</dt><dd>${escapar(E.doc.nombre)}</dd></div>
        <div><dt class="rotulo">Caracteres</dt><dd>${E.doc.texto.length.toLocaleString("es-CO")}</dd></div>
        <div><dt class="rotulo">Huella SHA-256</dt><dd><code class="huella">${escapar(E.doc.huella)}</code></dd></div>
      </dl>
      <p class="glosa">La huella va dentro del contrato. <code>dcgov validar-contrato --ddi &lt;fichero&gt;</code> la recalcula y rechaza el contrato si no coincide: una regla no cita «el manual», cita <em>esta</em> versión del manual.</p>
      <label class="campo"><span class="rotulo">Localizadores del documento — revise y corrija</span>
        <textarea id="locs" rows="3" spellcheck="false">${escapar(E.doc.localizadores.join(", "))}</textarea>
      </label>
      <p class="glosa">Propuestos leyendo el texto; los confirma usted. Una cita cuyo localizador no esté en esta lista no entra, y eso es deliberado: el ancla la declara quien conoce el documento, no el portal.</p>`;
    const area = $("#locs");
    area.addEventListener("change", () => {
      E.doc.localizadores = area.value.split(/[,\s]+/).map((s) => s.trim()).filter(Boolean);
      E.reglas = []; E.rechazos = []; pintarReglas(); pintarContrato();
    });
  }

  // ---------------------------------------------------------- paso 3: reglas

  /* La compuerta y el censo, que es el paso que decide. Una propuesta pasa por
   * `validar` -su forma y su procedencia- y sólo si pasa se contrasta con los
   * datos. Lo que el censo devuelve a revisión no entra al contrato. */
  function admitir(p) {
    const cols = E.datos.columnas;
    const locs = E.doc ? E.doc.localizadores : [];
    const motivo = n.validar(p, cols, locs, E.doc ? E.doc.texto : "");
    if (motivo) { E.rechazos.push({ p, motivo, donde: "compuerta" }); return false; }
    // El umbral es un presupuesto por celda (Enmienda 5): una regla de dos
    // columnas marca dos celdas por fila, y su umbral es la mitad.
    p.censo = n.censar(p, E.datos.registros, n.UMBRAL_CENSO / Math.max(1, (p.columnas || []).length));
    p.censo.muestra = `${E.datos.registros.length} filas de ${E.datos.nombre}`;
    if (p.censo.veredicto !== "aceptada") {
      E.rechazos.push({ p, motivo: p.censo.motivo || p.censo.veredicto, donde: "censo" });
      return false;
    }
    E.reglas.push(p);
    return true;
  }

  function reglaDelFormulario() {
    const v = (id) => ($(id) ? $(id).value.trim() : "");
    const citas = $$("#citas .cita-fila").map((f) => ({
      localizador: $(".cita-loc", f).value.trim(),
      texto: $(".cita-texto", f).value.trim(),
    })).filter((c) => c.localizador || c.texto);
    return {
      expresion: v("#expresion"),
      descripcion: v("#descripcion"),
      dimension: v("#dimension"),
      columnas: v("#columnas").split(/[,\s]+/).map((s) => s.trim()).filter(Boolean),
      citas,
      autoria: { origen: "manual" },
    };
  }

  function filaDeCita(loc, texto) {
    const f = document.createElement("div");
    f.className = "cita-fila";
    f.innerHTML = `
      <input class="cita-loc" placeholder="V29" spellcheck="false" value="${escapar(loc || "")}">
      <input class="cita-texto" placeholder="el texto literal del documento que sostiene la regla" value="${escapar(texto || "")}">
      <button type="button" class="quitar" title="quitar esta cita">×</button>`;
    $(".quitar", f).addEventListener("click", () => f.remove());
    return f;
  }

  function pintarReglas() {
    const caja = $("#admitidas");
    const malas = $("#rechazadas");
    if (!caja) return;
    if (!E.reglas.length) {
      caja.innerHTML = `<p class="glosa">Todavía no hay ninguna regla admitida.</p>`;
    } else {
      caja.innerHTML = `
        <div class="tabla-caja"><table>
          <thead><tr><th>Regla</th><th>Dimensión</th><th>Cita</th><th class="num">Evaluables</th><th class="num">Violan</th><th class="num">Tasa</th></tr></thead>
          <tbody>${E.reglas.map((r, i) => `
            <tr>
              <td><span class="linea">${escapar(r.expresion)}</span><p class="desc">${escapar(r.descripcion)}</p></td>
              <td>${escapar(r.dimension)}</td>
              <td>${r.citas.map((c) => `<code>${escapar(c.localizador)}</code>`).join(" ")}</td>
              <td class="num">${r.censo.evaluables.toLocaleString("es-CO")}</td>
              <td class="num">${r.censo.violacionesNativas.toLocaleString("es-CO")}</td>
              <td class="num">${pct(r.censo.tasa)}</td>
            </tr>`).join("")}</tbody>
        </table></div>`;
    }
    if (!E.rechazos.length) {
      malas.innerHTML = "";
    } else {
      malas.innerHTML = `
        <h3>Lo que no entró, y por qué</h3>
        <p class="glosa">Esta lista es el resultado, no un error del portal. Una propuesta devuelta con su motivo es lo que distingue una cadena con compuertas de una que acepta lo que le llega.</p>
        <ul class="motivos">${E.rechazos.map((x) => `
          <li>
            <span class="donde ${x.donde}">${x.donde === "censo" ? "censo" : "compuerta"}</span>
            <span class="linea">${escapar(x.p.expresion || "(sin expresión)")}</span>
            <span class="porque">${escapar(x.motivo.replace("registros oficiales", "registros entregados"))}</span>
          </li>`).join("")}</ul>`;
    }
  }

  // -------------------------------------------- las propuestas, pedidas a Claude

  let sample = null;

  const INSTRUCCION = `Eres un proponente de reglas de calidad de datos. Te doy el texto de un documento que define las variables de una tabla, y los nombres de las columnas de esa tabla.

Propón reglas de calidad que el DOCUMENTO sostenga. Cada regla debe citar el texto literal del documento que la sostiene. No inventes citas ni cifras: si el documento no declara un límite, no propongas una regla con ese límite.

Prefiere reglas que relacionen DOS O MÁS columnas, que es lo que no se puede deducir mirando los datos.

Responde SOLO con un objeto JSON, sin texto alrededor y sin vallas de código, con esta forma:
{"reglas": [{"expresion": "...", "descripcion": "...", "dimension": "...", "columnas": ["..."], "citas": [{"localizador": "...", "texto": "..."}]}]}

Reglas de la expresión: es una condición booleana sobre UNA fila, en SQL, y se evalúa en el navegador con un intérprete pobre. Usa sólo comparaciones (= <> < <= > >=), IN (...), IS NULL, IS NOT NULL, AND y OR. No uses subconsultas, funciones de ventana, SELECT, CAST ni conversiones de tipo.
La dimensión es una de: accuracy, completeness, conformity, consistency, coverage, timeliness, uniqueness.
El localizador de cada cita es uno de los que te doy, exactamente como te lo doy.
El texto de cada cita es una copia literal de una parte del documento.`;

  async function pedirAClaude() {
    if (!sample || !E.datos || !E.doc) return;
    const boton = $("#pedir");
    boton.disabled = true;
    const antes = boton.textContent;
    boton.textContent = "preguntando…";
    aviso("#aviso-reglas", "Claude está leyendo el documento. Lo que proponga pasa después por la compuerta de citas, igual que en el experimento.", "");
    try {
      const entrada = [
        INSTRUCCION,
        "",
        "COLUMNAS DE LA TABLA: " + E.datos.columnas.join(", "),
        "LOCALIZADORES DISPONIBLES: " + E.doc.localizadores.join(", "),
        "",
        "DOCUMENTO:",
        E.doc.texto.slice(0, 60000),
      ].join("\n");
      const r = await sample.json(entrada, { modelTier: "complex" });
      const lista = (r && (r.reglas || r.rules)) || (Array.isArray(r) ? r : []);
      if (!lista.length) {
        aviso("#aviso-reglas", "Claude no devolvió ninguna propuesta en la forma pedida.", "mal");
        return;
      }
      const antesN = E.reglas.length;
      for (const bruta of lista) {
        admitir({
          expresion: n.texto(bruta.expresion),
          descripcion: n.texto(bruta.descripcion),
          dimension: n.texto(bruta.dimension).toLowerCase(),
          columnas: (bruta.columnas || []).map((c) => n.texto(c)),
          citas: (bruta.citas || []).map((c) => ({
            localizador: n.texto(c.localizador), texto: n.texto(c.texto),
          })),
          autoria: { origen: "llm", modelo: "claude (a través del portal)" },
        });
      }
      pintarReglas(); pintarContrato();
      const puestas = E.reglas.length - antesN;
      aviso("#aviso-reglas",
        `${lista.length} propuestas; ${puestas} pasaron la compuerta y el censo, ${lista.length - puestas} no.`,
        puestas ? "bien" : "mal");
    } catch (err) {
      const codigo = (err && err.code) || "";
      aviso("#aviso-reglas",
        codigo === "rate_limited" ? "Demasiadas peticiones seguidas; espere un momento."
          : codigo === "not_granted" ? "No hay permiso para preguntarle a Claude desde esta página."
            : "No se pudo completar la petición: " + ((err && err.message) || codigo || "error"),
        "mal");
    } finally {
      boton.disabled = false;
      boton.textContent = antes;
    }
  }

  // -------------------------------------------------------- paso 4: contrato

  let downloads = null;

  function pintarContrato() {
    const caja = $("#contrato");
    if (!caja) return;
    if (!E.datos || !E.doc || !E.reglas.length) {
      E.contrato = null;
      caja.innerHTML = `<p class="glosa">El contrato se arma cuando haya datos, documento y al menos una regla admitida.</p>`;
      $("#reproches").innerHTML = "";
      return;
    }
    E.contrato = n.contrato(
      { nombre: nombreTabla(), tabla: nombreTabla(), clave: E.clave },
      E.datos.perfil, E.reglas, E.doc, "quien usa el portal",
    );
    const texto = JSON.stringify(E.contrato, null, 2);
    caja.innerHTML = `
      <div class="barra">
        <button type="button" id="copiar">copiar el contrato</button>
        <button type="button" id="guardar">descargar contrato.json</button>
      </div>
      <pre class="json" tabindex="0">${escapar(texto)}</pre>`;
    $("#copiar").addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(texto); aviso("#aviso-contrato", "Copiado.", "bien"); }
      catch (_) { aviso("#aviso-contrato", "El navegador no dejó copiar; seleccione el texto a mano.", "mal"); }
    });
    const guardar = $("#guardar");
    if (!downloads) guardar.hidden = true;
    else guardar.addEventListener("click", async () => {
      try {
        await downloads.save({ filename: "contrato.json", data: texto });
      } catch (err) {
        aviso("#aviso-contrato", "No se guardó el fichero. Use el botón de copiar.", "mal");
      }
    });

    const faltas = n.reproches({ nombre: nombreTabla(), clave: E.clave }, E.datos.perfil, E.reglas);
    $("#reproches").innerHTML = !faltas.length
      ? `<p class="glosa">El contrato no tiene reproches de armazón. Lo que no dice ninguna compuerta es si las reglas son las que hacen falta: eso lo sabe quien conoce los datos.</p>`
      : `<h3>Lo que este contrato todavía no protege</h3>
         <ul class="lista">${faltas.map((f) => `<li>${escapar(f)}</li>`).join("")}</ul>`;
  }

  function nombreTabla() {
    const base = (E.datos.nombre || "tabla").replace(/\.[a-z]+$/i, "");
    return base.toLowerCase().replace(/[^a-z0-9_]+/g, "_").replace(/^_+|_+$/g, "") || "tabla";
  }

  // ------------------------------------------------------------------ demo

  async function cargarEjemplo() {
    const ej = window.dcgovEjemplo;
    if (!ej) return;
    ponerDatos(ej.fichero, ej.csv);
    await ponerDocumento(ej.documento, ej.texto);
    for (const r of ej.reglas) admitir(JSON.parse(JSON.stringify(r)));
    pintarReglas(); pintarContrato();
    aviso("#aviso-datos", `Ejemplo sintético cargado: ${ej.nota}`, "bien");
    $("#taller").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  // ------------------------------------------------------------------ enlaces

  function enganchar() {
    const zona = $("#suelta-csv");
    const entrada = $("#csv");
    entrada.addEventListener("change", (ev) => { if (ev.target.files[0]) tomarCsv(ev.target.files[0]); });
    ["dragover", "dragenter"].forEach((e) => zona.addEventListener(e, (ev) => {
      ev.preventDefault(); zona.classList.add("encima");
    }));
    ["dragleave", "drop"].forEach((e) => zona.addEventListener(e, () => zona.classList.remove("encima")));
    zona.addEventListener("drop", (ev) => {
      ev.preventDefault();
      const f = ev.dataTransfer.files[0];
      if (f) tomarCsv(f);
    });

    $("#doc-fichero").addEventListener("change", async (ev) => {
      const f = ev.target.files[0];
      if (!f) return;
      const bytes = new Uint8Array(await f.arrayBuffer());
      await ponerDocumento(f.name, new TextDecoder("utf-8").decode(bytes), bytes);
      $("#doc-texto").value = "";
    });
    $("#usar-texto").addEventListener("click", async () => {
      const t = $("#doc-texto").value;
      if (t.trim().length < 50) {
        aviso("#aviso-doc", "Pegue el texto de la documentación: con menos de cincuenta caracteres no hay nada que citar.", "mal");
        return;
      }
      await ponerDocumento("documentación pegada en el portal", t);
      aviso("#aviso-doc", "Documento tomado y con huella calculada.", "bien");
    });

    $("#anadir-cita").addEventListener("click", () => $("#citas").appendChild(filaDeCita()));
    $("#citas").appendChild(filaDeCita());

    $("#probar").addEventListener("click", () => {
      if (!E.datos) { aviso("#aviso-reglas", "Primero los datos.", "mal"); return; }
      if (!E.doc) { aviso("#aviso-reglas", "Primero el documento: sin documento no hay procedencia que comprobar.", "mal"); return; }
      const antes = E.reglas.length;
      const bien = admitir(reglaDelFormulario());
      pintarReglas(); pintarContrato();
      aviso("#aviso-reglas",
        bien ? "Admitida: la cita está en el documento y el censo no la refuta."
          : "No entró. El motivo está abajo, con las demás.",
        bien && E.reglas.length > antes ? "bien" : "mal");
    });

    $("#ejemplo").addEventListener("click", cargarEjemplo);
  }

  /* Las capacidades se piden después de pintar y nunca antes: la página tiene
   * que funcionar sin ninguna. Sin `sample` el taller sigue sirviendo -las
   * reglas se escriben a mano- y sin `downloads` el contrato se copia. */
  async function capacidades() {
    if (!window.claude || !window.claude.use) return;
    try {
      sample = await window.claude.use("sample");
    } catch (_) { sample = null; }
    try {
      downloads = await window.claude.use("downloads");
    } catch (_) { downloads = null; }
    const caja = $("#con-claude");
    if (sample) caja.hidden = false;
    else {
      caja.hidden = true;
      $("#sin-claude").hidden = false;
    }
    if (E.contrato) pintarContrato();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => { enganchar(); capacidades(); });
  } else { enganchar(); capacidades(); }
})();

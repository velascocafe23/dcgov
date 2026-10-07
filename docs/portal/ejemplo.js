/* Un ejemplo SINTÉTICO para que el taller se pueda probar sin traer datos.
 *
 * POR QUÉ ES SINTÉTICO, Y POR QUÉ SE DICE. El experimento de la tesis corre
 * sobre los microdatos de Estadísticas Vitales de nacimientos 2023 del DANE, que
 * son 575.000 registros y no se publican desde aquí. Lo que va en este fichero
 * son treinta filas inventadas a mano y un texto de doce líneas escrito para la
 * ocasión, con la forma de un manual de variables.
 *
 * Sirve para ver la cadena funcionando -documento, cita, censo, contrato- y para
 * ver las compuertas rechazar. No sirve como evidencia de nada, y el portal lo
 * dice donde se carga. Presentar datos inventados como si fueran los oficiales
 * sería, en un trabajo que se ocupa precisamente de la procedencia, el peor error
 * posible.
 *
 * Las violaciones están puestas a propósito: dos filas con más hijos nacidos
 * vivos que embarazos, una con la edad de la madre fuera del rango declarado y
 * un peso al nacer con el centinela del manual. Así el censo tiene algo que
 * encontrar y la tabla de resultados no sale toda en cero.
 */
window.dcgovEjemplo = {
  fichero: "nacimientos_ejemplo.csv",
  documento: "manual_de_variables_ejemplo.txt",
  nota: "treinta filas inventadas y un manual escrito para la ocasión. No son los microdatos del DANE.",

  csv: `row_id,sexo,edad_madre,n_emb,n_hijosv,peso_nac,area_nac,t_ges
1,1,27,2,2,3200,1,39
2,2,31,3,3,3450,1,40
3,1,19,1,1,2850,2,38
4,2,24,2,1,3100,1,39
5,1,36,4,4,3600,1,41
6,2,22,1,1,2990,3,37
7,1,29,3,2,3310,1,40
8,2,41,5,5,3050,1,38
9,1,17,1,1,2600,2,36
10,2,33,2,2,3400,1,39
11,1,26,1,2,3150,1,39
12,2,30,3,3,3520,1,40
13,1,23,2,2,3080,2,38
14,2,38,4,3,3290,1,40
15,1,20,1,1,2720,3,37
16,2,28,2,2,3380,1,39
17,1,35,3,3,3610,1,41
18,2,25,1,1,2960,1,38
19,1,58,2,2,3220,1,39
20,2,32,2,2,3410,1,40
21,1,21,1,1,2810,2,37
22,2,27,3,2,3270,1,39
23,1,34,2,3,3500,1,40
24,2,19,1,1,2680,3,36
25,1,31,2,2,3330,1,40
26,2,29,2,2,3190,1,39
27,1,24,1,1,2900,2,38
28,2,37,4,4,3550,1,41
29,1,,2,1,9999,1,39
30,2,26,2,2,3240,1,39
`,

  texto: `MANUAL DE VARIABLES — EJEMPLO PARA EL PORTAL DE dcgov

Este texto no es un documento oficial. Está escrito para que el taller del
portal se pueda probar, y tiene la forma de un manual de diligenciamiento: una
variable por entrada, con su definición y sus límites declarados.

Variable 11. SEXO DEL RECIÉN NACIDO: se registra 1 para masculino y 2 para
femenino. No se admite ningún otro valor.

Variable 24. EDAD DE LA MADRE: edad en años cumplidos al momento del parto. Se
registra en un rango de edad entre los 10 y los 54 años.

Variable 29. NÚMERO DE HIJOS NACIDOS VIVOS: hace referencia al número de nacidos
vivos que ha tenido la madre en todo el curso de su vida, incluido el presente.
Debe ser mayor o igual 1 y menor a 20. En ningún caso puede superar el número de
embarazos declarado.

Variable 31. NÚMERO DE EMBARAZOS: número total de embarazos de la madre,
incluido el actual. Permite ingresar valores entre 1 y 24.

Variable 35. PESO AL NACER: peso en gramos. Se registra entre 500 y 6000 gramos.
Cuando el dato no se conoce se diligencia 9999, que no es un peso sino un
centinela de dato faltante.

Variable 41. ÁREA DE OCURRENCIA DEL NACIMIENTO: 1 cabecera municipal, 2 centro
poblado, 3 rural disperso.

Variable 44. TIEMPO DE GESTACIÓN: semanas completas de gestación, entre 22 y 44.
`,

  /* Cuatro reglas que el documento de arriba sostiene, y las cuatro pasan la
   * compuerta de citas. Dos entran. Las otras dos las devuelve el censo: la de
   * hijos y embarazos porque dos filas de treinta la violan (6,7 %, muy por
   * encima del 1 % del umbral) y la de la edad porque la fila 19 declara 58
   * años. Que dos no entren es la parte del ejemplo que hay que mirar: una
   * regla cierta según el manual y refutada por los datos vuelve a quien
   * gobierna, no al contrato. */
  reglas: [
    {
      expresion: "n_hijosv <= n_emb",
      descripcion: "Los hijos nacidos vivos no pueden superar el número de embarazos declarado.",
      dimension: "consistency",
      columnas: ["n_hijosv", "n_emb"],
      citas: [
        { localizador: "V29", texto: "En ningún caso puede superar el número de embarazos declarado" },
        { localizador: "V31", texto: "Permite ingresar valores entre 1 y 24" },
      ],
      autoria: { origen: "manual" },
    },
    {
      expresion: "sexo in ('1','2')",
      descripcion: "El sexo del recién nacido sólo admite los dos códigos que el manual declara.",
      dimension: "conformity",
      columnas: ["sexo"],
      citas: [{ localizador: "V11", texto: "se registra 1 para masculino y 2 para femenino" }],
      autoria: { origen: "manual" },
    },
    {
      expresion: "t_ges >= 22 and t_ges <= 44",
      descripcion: "El tiempo de gestación cae en el rango de semanas que el manual declara.",
      dimension: "conformity",
      columnas: ["t_ges"],
      citas: [{ localizador: "V44", texto: "semanas completas de gestación, entre 22 y 44" }],
      autoria: { origen: "manual" },
    },
    {
      expresion: "edad_madre >= 10 and edad_madre <= 54",
      descripcion: "La edad de la madre cae en el rango que el manual declara para esa variable.",
      dimension: "conformity",
      columnas: ["edad_madre"],
      citas: [{ localizador: "V24", texto: "en un rango de edad entre los 10 y los 54 años" }],
      autoria: { origen: "manual" },
    },
  ],
};

"""
Los guiones de "El autogol". Cada historia es una lista de (frase, escena).

* delante de una palabra = en esa palabra aparece la cifra o el golpe de la escena.
Las cifras van escritas a mano, pero comprueba.py las recalcula todas con los datos:
si alguna deja de cuadrar, el video no se monta.
"""
GOL = ("Y ahora... ¡el autogol!", ("autogol", {}))
M, B, A, S = "Real Madrid", "Barcelona", "Ath Madrid", "Sociedad"
HISTORIAS = {}


def historia(clave, titulo, portada, pie, etiquetas, guion, nota=""):
    HISTORIAS[clave] = dict(clave=clave, titulo=titulo, portada=portada, pie=pie, etiquetas=etiquetas, guion=guion, nota=nota)


historia("amarillas", "Faltas por amarilla: Madrid y Barça", ("¿A QUIÉN LE SACAN", "ANTES LA AMARILLA?", [M, B]),
    "Al Madrid, una cada 4 faltas. Al Barça, una cada 7. ¿Caso cerrado? Espera al autogol.", ["RealMadrid", "FCBarcelona", "Arbitros"], [
    ("Al Madrid le sacan una amarilla *cada *cuatro *faltas. Al Barça, *una cada *siete.",
     ("duelo", dict(a=(M, "4", "UNA AMARILLA CADA", "FALTAS", 4), b=(B, "7", "UNA AMARILLA CADA", "FALTAS", 7), cues=((0, 1, 2), (3, 4, 4))))),
    ("Es la mayor diferencia en veintidós temporadas.",
     ("serie", dict(t=("LA MAYOR DIFERENCIA", "EN 22 TEMPORADAS"), sub="DISTANCIA ENTRE LOS DOS, EN FALTAS POR AMARILLA", v="dif_amarillas", eje=("05/06", "26/27"), ultimo="ESTE AÑO"))),
    ("Y encima, el *Madrid es el que menos faltas hace de toda la Liga.", ("tabla", dict(t="FALTAS POR PARTIDO", p="LALIGA 2026/27, HASTA LA J17", v="faltas_2026", d=[M]))),
    ("Si eres del Madrid, ya tienes la tarde *hecha.", ("fan", dict(t="SI ERES DEL MADRID", b=["¿Lo veis?", "Llevo años diciéndolo"], r="TARDE HECHA"))),
    GOL,
    ("Temporada veinte *veintiuno.", ("ano", dict(de=26, a=20))),
    ("El que menos faltas hacía era el *Barça.", ("tabla", dict(t="FALTAS POR PARTIDO", p="LALIGA 2020/21", v="faltas_2020", d=[B]))),
    ("¿Y al que antes le sacaban la amarilla?", ("pregunta", dict(a="¿Y A QUIÉN LE SACABAN", b="ANTES LA AMARILLA?"))),
    ("También al Barça: *una cada *cinco. Al Madrid, *una cada *siete.",
     ("duelo", dict(a=(B, "5", "UNA AMARILLA CADA", "FALTAS", 5), b=(M, "7", "UNA AMARILLA CADA", "FALTAS", 7), cues=((0, 1, 1), (2, 3, 3)), p="TEMPORADA 2020/21"))),
    ("¡Justo *al revés!", ("grito", dict(a="JUSTO", b="AL REVÉS", f=B, reves=True))),
    ("Si miras las veintidós temporadas, el marcador va casi empatado: *doce veces salió mejor parado el Madrid. *Diez, el Barça.",
     ("cuentas", dict(t="22 TEMPORADAS", sub="¿A QUIÉN LE SALIERON MÁS BARATAS LAS FALTAS?", a=M, b=B, v="dif_amarillas", m={0: "05/06", 15: "20/21", 21: "26/27"}))),
    ("Así que la próxima vez que alguien te hable de robo, *pregúntale de qué año.", ("final", dict(a="LA PRÓXIMA VEZ QUE", b="TE HABLEN DE ROBO…", c="¿DE QUÉ AÑO?"))),
    ], "Contamos también la primera amarilla de los expulsados. Datos hasta la jornada 17.")

historia("publico", "¿Barren los árbitros para casa?", ("¿BARREN LOS ÁRBITROS", "PARA CASA?", []),
    "21 temporadas seguidas con más amarillas al visitante. Hasta que quitaron al público.", ["Arbitros", "Futbol"], [
    ("Los árbitros *barren para casa.", ("grito", dict(a="LOS ÁRBITROS", b="BARREN PARA CASA"))),
    ("Y hay datos: desde dos mil cinco, al visitante le sacan más amarillas que al local. Todas las temporadas. *Veintiuna de veintiuna.",
     ("serie", dict(t=("MÁS AMARILLAS", "AL VISITANTE"), sub="AMARILLAS DE MÁS POR PARTIDO, CADA TEMPORADA", v="dif_casa", eje=("05/06", "25/26"), todas="21 DE 21"))),
    ("Si tu equipo perdió fuera, ya sabes a quién echarle la *culpa.", ("fan", dict(t="SI PERDISTE FUERA", b=["Nos han robado", "Como siempre"], r="LA CULPA, DEL ÁRBITRO"))),
    GOL,
    ("Junio de dos mil *veinte.", ("dato", dict(s="LA LIGA VUELVE", n="2020", i="JUNIO"))),
    ("La Liga vuelve con los estadios *vacíos.", ("dato", dict(s="JUNIO 2020 – MAYO 2021", n="0", i="ESPECTADORES"))),
    ("Once meses sin *público.", ("grito", dict(a="ONCE MESES", b="SIN PÚBLICO"))),
    ("¿Y las amarillas? Empate. *Dos coma veinticinco el local. *Dos coma veintisiete el visitante.",
     ("duelo", dict(a=("LOCAL", "2,25", "AMARILLAS", "POR PARTIDO", 0), b=("VISITANTE", "2,27", "AMARILLAS", "POR PARTIDO", 0), p="SIN PÚBLICO"))),
    ("Mismos árbitros. Mismo reglamento. Solo *faltabas tú.", ("grito", dict(a="SOLO", b="FALTABAS TÚ"))),
    ("Así que no es el árbitro. *Eres tú, desde la grada.", ("final", dict(a="ASÍ QUE NO ES", b="EL ÁRBITRO…", c="ERES TÚ"))),
    ], "Sin público: del 11 de junio de 2020 al 10 de mayo de 2021, 460 partidos.")

historia("remontadas", "El rey de las remontadas", ("¿QUIÉN ES EL REY DE", "LAS REMONTADAS?", [M, B]),
    "El Madrid es quien más partidos ha remontado. Pero mira quién va segundo, y por cuánto.", ["RealMadrid", "FCBarcelona", "Remontada"], [
    ("¿El rey de las remontadas? El *Madrid.", ("grito", dict(a="EL REY DE LAS", b="REMONTADAS", f=M))),
    ("Desde mil novecientos noventa y cinco, *cuarenta y seis veces se ha ido perdiendo al descanso y ha acabado ganando.",
     ("dato", dict(s="PERDÍA AL DESCANSO Y GANÓ", n="46", i="VECES EN LIGA DESDE 1995", f=M))),
    ("En Liga, nadie lo ha hecho *más.", ("grito", dict(a="EN LIGA", b="NADIE MÁS", f=M))),
    ("Si eres del Madrid, saca *pecho.", ("fan", dict(t="SI ERES DEL MADRID", b=["Noventa minuti…", "…son molto longo"], r="SACA PECHO"))),
    GOL,
    ("¿Sabes quién es el segundo? El *Barça, con cuarenta y una.", ("barras", dict(t="REMONTADAS EN LIGA", p="DESDE 1995", v="remontadas", d=1))),
    ("Y ahora lo bueno: de cada *cien veces que se va perdiendo,", ("dato", dict(s="Y AHORA LO BUENO: DE CADA", n="100", i="VECES QUE VA PERDIENDO"))),
    ("el Madrid remonta *veintidós. El Barça, *veintiuna.",
     ("duelo", dict(a=(M, "22", "DE CADA 100 VECES", "REMONTA", 0), b=(B, "21", "DE CADA 100 VECES", "REMONTA", 0)))),
    ("*Una de diferencia.", ("grito", dict(a="UNA DE", b="DIFERENCIA"))),
    ("Así que la próxima vez que alguien te hable del ADN del Madrid, *dile que en Barcelona tienen el mismo.", ("final", dict(a="EL ADN", b="DEL MADRID…", c="¿O DEL BARÇA?"))),
    ], "Partidos de Liga en los que iba perdiendo al descanso: Madrid, 205; Barça, 191. Datos hasta la jornada 17.")

historia("derbi", "El derbi madrileño desde 2013", ("¿QUIÉN MANDA", "EN EL DERBI?", [M, A]),
    "«El Atleti no sabe ganar al Madrid». Pues mira los 27 últimos derbis de Liga.", ["RealMadrid", "AtletideMadrid", "Derbi"], [
    ("El Atleti no sabe *ganarle al Madrid.", ("grito", dict(a="EL ATLETI NO SABE", b="GANAR AL MADRID", f=M))),
    ("Entre dos mil y dos mil trece se jugaron *veintitrés derbis de Liga.", ("dato", dict(s="LIGA, 2000–2013", n="23", i="DERBIS"))),
    ("El Madrid ganó *diecisiete. El Atleti... *cero.",
     ("duelo", dict(a=(M, "17", "DERBIS GANADOS", "DE 23", 0), b=(A, "0", "DERBIS GANADOS", "DE 23", 0), p="LIGA, 2000–2013"))),
    ("Si eres del Madrid, qué *tiempos.", ("fan", dict(t="SI ERES DEL MADRID", b=["Ni uno", "¡NI UNO!"], r="QUÉ TIEMPOS"))),
    GOL,
    ("Desde septiembre de dos mil trece van veintisiete derbis de Liga. El Madrid ha ganado *siete. El Atleti... *ocho.",
     ("cuentas", dict(t="27 DERBIS DE LIGA", sub="DESDE SEPTIEMBRE DE 2013, UNO A UNO. LOS EMPATES, EN GRIS", a=M, b=A, v="derbis"))),
    ("Ocho a siete. Y el último, también *rojiblanco: dos a uno.", ("duelo", dict(a=(A, "2", "METROPOLITANO", "", 0), b=(M, "1", "SEPTIEMBRE DE 2026", "", 0), p="EL ÚLTIMO DERBI", cues=((0, 0, 0), (0, 0, 0))))),
    ("Así que la próxima vez que alguien te diga que el Atleti no gana un derbi, *pregúntale en qué siglo vive.", ("final", dict(a="«EL ATLETI NO GANA", b="UN DERBI»", c="¿EN QUÉ SIGLO?"))),
    ], "Solo derbis de Liga. Además, 12 empates desde 2013.")

historia("rojas", "Rojas: Madrid y Barça desde 2005", ("¿A QUIÉN LE SACAN", "MÁS ROJAS?", [M, B]),
    "110 al Madrid, 76 al Barça. Ahora pregunta quién ha acabado una Liga entera sin ninguna.", ["RealMadrid", "FCBarcelona", "Arbitros"], [
    ("Desde dos mil cinco, al Madrid le han sacado *ciento diez rojas en Liga. Al Barça, *setenta y seis.",
     ("duelo", dict(a=(M, "110", "ROJAS EN LIGA", "DESDE 2005", -1), b=(B, "76", "ROJAS EN LIGA", "DESDE 2005", -1)))),
    ("¿Y a sus rivales? Jugando contra el Barça, *ciento treinta y siete. Contra el Madrid, *ciento trece.",
     ("duelo", dict(a=(B, "137", "ROJAS A SUS RIVALES", "DESDE 2005", -1), b=(M, "113", "ROJAS A SUS RIVALES", "DESDE 2005", -1)))),
    ("Si eres del Madrid, ya estás haciendo una *captura.", ("fan", dict(t="SI ERES DEL MADRID", b=["¿Lo veis?", "Esto lo guardo"], r="CAPTURA HECHA"))),
    GOL,
    ("¿Cuántas de esas Ligas ha acabado el Barça sin ver una sola *roja?", ("grito", dict(a="¿LIGAS DEL BARÇA", b="SIN UNA ROJA?", f=B))),
    ("*Ninguna.", ("dato", dict(s="LIGAS DEL BARÇA SIN UNA ROJA", n="0", i="DESDE 2005", f=B))),
    ("¿Y el Madrid? *Una. La veintiuno veintidós.", ("dato", dict(s="LIGAS DEL MADRID SIN UNA ROJA", n="1", i="LA 2021/22", f=M))),
    ("Treinta y ocho partidos y *ni una expulsión.", ("dato", dict(s="REAL MADRID, LIGA 2021/22", n="0", i="ROJAS EN 38 PARTIDOS", f=M))),
    ("Así que la próxima vez que alguien cuente las rojas, *que las cuente todas.", ("final", dict(a="SI CUENTAS", b="LAS ROJAS…", c="TODAS"))),
    ], "Datos hasta la jornada 17 de 2026/27.")

historia("colista", "El líder contra el último", ("¿PIERDE EL LÍDER", "CONTRA EL ÚLTIMO?", []),
    "Solo ha pasado cinco veces desde 1993. Adivina quién ha caído dos.", ["FCBarcelona", "Espanyol", "Leganes"], [
    ("El líder contra el último. Tres puntos *regalados.", ("grito", dict(a="LÍDER CONTRA ÚLTIMO", b="3 PUNTOS"))),
    ("Desde mil novecientos noventa y tres ha pasado *cuarenta y cuatro veces.", ("dato", dict(s="LÍDER CONTRA ÚLTIMO, DESDE 1993", n="44", i="PARTIDOS"))),
    ("El último solo ha ganado *cinco.", ("dato", dict(s="EL ÚLTIMO LE GANÓ AL LÍDER", n="5", i="VECES DE 44"))),
    ("Así que si tu equipo va primero, *tranquilo.", ("fan", dict(t="SI VAS PRIMERO", b=["Hoy rotamos", "¿Contra quién era?"], r="TRANQUILO"))),
    GOL,
    ("Dos mil nueve. El Barça de Guardiola, líder con *diez puntos de ventaja.", ("dato", dict(s="EL BARÇA DE GUARDIOLA, 2009", n="+10", i="LÍDER", f=B))),
    ("Llega el último, el Espanyol, y gana *uno a dos en el Camp Nou.",
     ("duelo", dict(a=(B, "1", "LÍDER", "", 0), b=("Espanol", "2", "ÚLTIMO", "", 0), p="21 DE FEBRERO DE 2009", cues=((0, 0, 0), (0, 0, 0))))),
    ("Dos mil *dieciocho.", ("dato", dict(s="Y NUEVE AÑOS DESPUÉS", n="2018", i="SEPTIEMBRE", f=B))),
    ("El Barça de Messi, líder otra *vez.", ("grito", dict(a="EL BARÇA DE MESSI", b="LÍDER OTRA VEZ", f=B))),
    ("Visita al último, el Leganés: *dos a uno.",
     ("duelo", dict(a=("Leganes", "2", "ÚLTIMO", "", 0), b=(B, "1", "LÍDER", "", 0), p="26 DE SEPTIEMBRE DE 2018", cues=((0, 0, 0), (0, 0, 0))))),
    ("De las cinco, *dos.", ("dato", dict(s="DE ESAS CINCO VECES", n="2", i="FUERON DEL BARÇA", f=B))),
    ("Ningún otro líder ha picado dos *veces.", ("grito", dict(a="NINGÚN OTRO LÍDER", b="HA PICADO DOS VECES"))),
    ("Así que la próxima vez que alguien te diga que es un partido fácil, *mira quién va último.", ("final", dict(a="¿UN PARTIDO", b="FÁCIL?", c="MIRA AL ÚLTIMO"))),
    ], "Contamos desde la quinta jornada de cada Liga.")

historia("invierno", "El campeón de invierno", ("¿GANA LA LIGA EL", "CAMPEÓN DE INVIERNO?", []),
    "25 de 33 veces, sí. Pero en 2004 el Madrid le sacaba 8 puntos al segundo…", ["RealMadrid", "CampeonDeInvierno"], [
    ("El campeón de invierno *gana la Liga.", ("grito", dict(a="CAMPEÓN DE INVIERNO", b="LIGA EN MAYO"))),
    ("Desde mil novecientos noventa y tres, *veinticinco de treinta y tres veces.", ("dato", dict(s="CAMPEONES DE INVIERNO QUE ACABARON PRIMEROS", n="25", i="DE 33"))),
    ("Y si llega con *siete puntos de ventaja o más,", ("dato", dict(s="Y SI LLEGA CON", n="+7", i="PUNTOS DE VENTAJA"))),
    ("siempre: *ocho de ocho.", ("dato", dict(s="CON 7 PUNTOS O MÁS DE VENTAJA", n="8", i="DE 8"))),
    ("Si eres del que va primero, ve pidiendo fiesta en el *trabajo.", ("fan", dict(t="SI VAS PRIMERO", b=["Jefe, en mayo…", "…no me esperes"], r="LIGA HECHA"))),
    GOL,
    ("Febrero de dos mil *cuatro.", ("dato", dict(s="EL MADRID DE LOS GALÁCTICOS", n="2004", i="FEBRERO", f=M))),
    ("El Madrid de Zidane, Ronaldo y Beckham le saca *ocho puntos al segundo.",
     ("dato", dict(s="VENTAJA DEL REAL MADRID", n="+8", i="PUNTOS", f=M))),
    ("Quedan *doce jornadas.", ("dato", dict(s="Y QUEDAN", n="12", i="JORNADAS", f=M))),
    ("¿Cómo acabó? *Cuarto. Perdió los cinco últimos partidos.",
     ("lista", dict(t="ASÍ ACABÓ LA LIGA", p="2003/04", f=[("1  Valencia", "77", "Valencia"), ("2  Barça", "72", B), ("3  Deportivo", "71", "La Coruna"), ("4  Real Madrid", "70", M)], todas=True, d=3))),
    ("Así que la próxima vez que alguien celebre la Liga en enero, *enséñale dos mil cuatro.", ("final", dict(a="¿CELEBRAS LA LIGA", b="EN ENERO?", c="BUSCA 2004"))),
    ], "Liderato a mitad de Liga; en caso de empate a puntos, por diferencia de goles.")

historia("puntos42", "Con 42 puntos te salvas", ("¿CON 42 PUNTOS", "TE SALVAS?", []),
    "Lo dice todo el mundo. Que se lo cuenten al Mallorca.", ["Descenso", "RCDMallorca", "RealBetis"], [
    ("Con cuarenta y dos puntos te *salvas. Lo sabe todo el mundo.", ("grito", dict(a="CON 42 PUNTOS", b="TE SALVAS"))),
    ("Y a veces sobra: en dos mil dieciocho bastaban *treinta.", ("dato", dict(s="LIGA 2017/18: PARA SALVARSE BASTABAN", n="30", i="PUNTOS"))),
    ("Así que si tu equipo llega, *respira.", ("fan", dict(t="SI LLEGAS A 42", b=["Hecho", "El año que viene, Europa"], r="SALVADOS"))),
    GOL,
    ("El *Betis, dos mil. El *Zaragoza, dos mil ocho. Otra vez el *Betis, dos mil nueve. El *Dépor, dos mil once.",
     ("lista", dict(t="CON 42 O MÁS…", p="Y A SEGUNDA", f=[("Betis 1999/00", "42", "Betis"), ("Zaragoza 2007/08", "42", "Zaragoza"), ("Betis 2008/09", "42", "Betis"), ("Deportivo 2010/11", "43", "La Coruna")]))),
    ("Todos con cuarenta y dos o más. Todos, a *Segunda.", ("grito", dict(a="TODOS CON 42 O MÁS", b="TODOS, A SEGUNDA"))),
    ("¿Y el último? El *Mallorca, la temporada pasada.", ("grito", dict(a="¿Y EL ÚLTIMO?", b="EL MALLORCA", f="Mallorca"))),
    ("*Cuarenta y dos puntos, y a Segunda.", ("dato", dict(s="MALLORCA, LIGA 2025/26", n="42", i="PUNTOS, Y A SEGUNDA", f="Mallorca"))),
    ("Así que la próxima vez que alguien saque la calculadora, *quítasela.", ("final", dict(a="SI ALGUIEN SACA", b="LA CALCULADORA…", c="QUÍTASELA"))),
    ], "Ligas de 20 equipos con tres descensos directos (desde 1999/00).")

historia("fino", "¿Quién pega más, el Atleti o la Real?", ("¿QUIÉN HACE", "MÁS FALTAS?", [A, S]),
    "El Atleti tiene la fama. Las faltas, otro.", ["AtletideMadrid", "RealSociedad", "Cholismo"], [
    ("El Atleti del Cholo es el equipo que más *pega.", ("grito", dict(a="EL ATLETI DEL CHOLO", b="PEGA", f=A))),
    ("Y un año fue verdad: en la dos mil once doce, *dieciocho faltas por partido.", ("dato", dict(s="ATLETI, LIGA 2011/12", n="18", i="FALTAS POR PARTIDO", f=A))),
    ("El *primero de la Liga.", ("tabla", dict(t="FALTAS POR PARTIDO", p="LALIGA 2011/12", v="mas_faltas_2011", d=[A]))),
    ("Si no soportas al Cholo, ya estás *sonriendo.", ("fan", dict(t="SI NO TRAGAS AL CHOLO", b=["Si es que pegan", "Lo sabía"], r="LO SABÍA"))),
    GOL,
    ("Hay un equipo con fama de fino que ha hecho más faltas que el Atleti en las seis últimas Ligas. En las *seis.", ("pregunta", dict(a="¿QUIÉN HA HECHO", b="MÁS FALTAS?"))),
    ("La *Real Sociedad.", ("lista", dict(t="FALTAS POR PARTIDO", p="REAL SOCIEDAD Y ATLETI", v="real_atleti", todas=True))),
    ("En la veintidós veintitrés fue *la que más hizo de toda la Liga. El Atleti, *decimoséptimo.", ("tabla", dict(t="FALTAS POR PARTIDO", p="LALIGA 2022/23", v="mas_faltas_2022", d=[S, A]))),
    ("Así que la próxima vez que alguien te hable del fútbol fino de la Real, *mírale las espinilleras.", ("final", dict(a="¿FÚTBOL FINO,", b="EL DE LA REAL?", c="ESPINILLERAS"))),
    ])

historia("sevillano", "El derbi sevillano", ("¿QUIÉN MANDA", "EN SEVILLA?", ["Sevilla", "Betis"]),
    "El Sevilla gana los derbis. ¿Y el Betis?", ["SevillaFC", "RealBetis", "Derbi"], [
    ("El derbi sevillano tiene dueño: el *Sevilla.", ("grito", dict(a="EL DERBI ES", b="DEL SEVILLA", f="Sevilla"))),
    ("En Liga, desde mil novecientos noventa y tres, *veintiuna victorias. El Betis, *once.",
     ("cuentas", dict(t="53 DERBIS DE LIGA", sub="DESDE 1993, UNO A UNO. LOS EMPATES, EN GRIS", a="Sevilla", b="Betis", v="sevillanos"))),
    ("Si eres del Sevilla, ya estás *sonriendo.", ("fan", dict(t="SI ERES DEL SEVILLA", b=["¿Once?", "Pobrecitos"], r="DUEÑOS"))),
    GOL,
    ("¿Quién ha quedado por encima en las cuatro últimas Ligas? *El Betis. En las cuatro.", ("lista", dict(t="LAS 4 ÚLTIMAS LIGAS", p="PUNTOS: BETIS Y SEVILLA", v="betis_sevilla", todas=True))),
    ("En la veinticuatro veinticinco le sacó *diecinueve puntos. El Sevilla se salvó por uno.", ("dato", dict(s="BETIS 60, SEVILLA 41", n="19", i="PUNTOS DE DIFERENCIA", f="Betis"))),
    ("Así que la próxima vez que te restrieguen un derbi, *enseña la clasificación.", ("final", dict(a="SI TE RESTRIEGAN", b="UN DERBI…", c="LA TABLA"))),
    ], "Derbis de Liga en Primera. Además, 21 empates.")

historia("clasico", "¿Quién manda en el Clásico?", ("¿QUIÉN MANDA", "EN EL CLÁSICO?", [M, B]),
    "El Barça gana 31 a 22 desde 1993. Y entonces llegó 2019.", ["RealMadrid", "FCBarcelona", "ElClasico"], [
    ("¿Quién manda en el Clásico? El *Barça.", ("grito", dict(a="EL CLÁSICO ES", b="DEL BARÇA", f=B))),
    ("En Liga, desde mil novecientos noventa y tres, *treinta y una victorias. El Madrid, *veintidós.",
     ("cuentas", dict(t="67 CLÁSICOS DE LIGA", sub="DESDE 1993, UNO A UNO. LOS EMPATES, EN GRIS", a=B, b=M, v="clasicos"))),
    ("Si eres del Barça, ya lo *sabías.", ("fan", dict(t="SI ERES DEL BARÇA", b=["Qué novedad", "Siguiente"], r="YA LO SABÍA"))),
    GOL,
    ("Entre dos mil diecinueve y dos mil veinticuatro se jugaron *diez clásicos de Liga.", ("dato", dict(s="LIGA, 2019–2024", n="10", i="CLÁSICOS"))),
    ("El Barça ganó *dos. El Madrid, *siete.",
     ("duelo", dict(a=(B, "2", "CLÁSICOS GANADOS", "DE 10", 0), b=(M, "7", "CLÁSICOS GANADOS", "DE 10", 0), p="LIGA, 2019–2024"))),
    ("¿Y justo antes? Al revés: *catorce para el Barça, *cuatro para el Madrid.",
     ("duelo", dict(a=(B, "14", "CLÁSICOS GANADOS", "DE 22", 0), b=(M, "4", "CLÁSICOS GANADOS", "DE 22", 0), p="LIGA, 2008–2019"))),
    ("El Clásico no tiene dueño. Tiene *rachas.", ("grito", dict(a="NO TIENE DUEÑO", b="TIENE RACHAS"))),
    ("Así que la próxima vez que alguien te diga que manda él, *dale cinco años.", ("final", dict(a="«AQUÍ MANDO", b="YO»", c="DALE 5 AÑOS"))),
    ], "Solo clásicos de Liga. Además, 14 empates.")

historia("unocero", "El 1-0 del Cholo", ("¿QUIÉN GANA MÁS", "POR 1-0?", [A]),
    "El Atleti, claro. Lo que no te esperas es el tercero de la lista.", ["AtletideMadrid", "FCBarcelona", "Cholismo"], [
    ("Uno a cero y a *casa: el Atleti del Cholo.", ("grito", dict(a="1-0", b="Y A CASA", f=A))),
    ("Desde la temporada en que llegó, *noventa y seis victorias por uno a cero en Liga.", ("dato", dict(s="VICTORIAS POR 1-0 DESDE 2011/12", n="96", i="EN LIGA", f=A))),
    ("Nadie gana *tanto así.", ("grito", dict(a="NADIE GANA", b="TANTO ASÍ", f=A))),
    ("Si te duermes viendo al Atleti, hoy tienes *razón.", ("fan", dict(t="SI TE DUERMES CON ÉL", b=["Despiértame…", "…en el 90"], r="TENÍAS RAZÓN"))),
    GOL,
    ("¿Sabes quién es el tercero de la lista? *El Barça.", ("barras", dict(t="VICTORIAS POR 1-0", p="LIGA, DESDE 2011/12", v="uno_cero", d=2))),
    ("*Sesenta y tres. Más que el *Getafe, más que el *Valencia y más que el *Madrid, que lleva cuarenta.",
     ("lista", dict(t="VICTORIAS POR 1-0", p="LIGA, DESDE 2011/12", f=[("Barça", "63", B), ("Getafe", "52", "Getafe"), ("Valencia", "58", "Valencia"), ("Real Madrid", "40", M)]))),
    ("Así que la próxima vez que alguien se ría del uno a cero del Cholo, *pregúntale de qué equipo es.", ("final", dict(a="¿TE RÍES DEL", b="1-0 DEL CHOLO?", c="¿DE QUIÉN ERES?"))),
    ], "Datos hasta la jornada 17 de 2026/27.")

historia("riazor", "Riazor y el Madrid", ("¿CAMPO MALDITO", "PARA EL MADRID?", ["La Coruna", M]),
    "16 visitas seguidas sin ganar. Y luego vino 2010.", ["RealMadrid", "Deportivo", "Riazor"], [
    ("Riazor, el campo *maldito del Madrid.", ("grito", dict(a="RIAZOR", b="CAMPO MALDITO", f="La Coruna"))),
    ("Entre mil novecientos noventa y tres y dos mil ocho fue *dieciséis veces.", ("dato", dict(s="EL MADRID EN RIAZOR, 1993–2008", n="16", i="VISITAS", f="La Coruna"))),
    ("Ganó... *cero.", ("dato", dict(s="16 VISITAS DEL MADRID, 1993–2008", n="0", i="VICTORIAS", f="La Coruna"))),
    ("Si eres del Dépor, qué *recuerdos.", ("fan", dict(t="SI ERES DEL DÉPOR", b=["Qué noches", "Qué equipo"], r="QUÉ RECUERDOS"))),
    GOL,
    ("Desde dos mil diez ha vuelto ocho veces. Ha ganado *siete y ha empatado una.", ("lista", dict(t="EL MADRID EN RIAZOR", p="DESDE 2010", v="riazor", todas=True))),
    ("*Dos a ocho. *Dos a seis. Y este diciembre, *cero a tres.", ("lista", dict(t="DÉPOR – MADRID", p="EN RIAZOR", f=[("2014", "2-8", M), ("2017", "2-6", M), ("Diciembre de 2026", "0-3", M)]))),
    ("Así que la próxima vez que alguien te hable de campos malditos, *pregúntale cuándo caducan.", ("final", dict(a="¿CAMPO", b="MALDITO?", c="YA CADUCÓ"))),
    ], "Partidos de Liga en Primera.")

historia("valencia", "Valencia y Villarreal", ("¿QUIÉN MANDA", "EN EL DERBI?", ["Valencia", "Villarreal"]),
    "El Villarreal gana los derbis. Ahora pregunta por las Ligas.", ["ValenciaCF", "VillarrealCF", "Derbi"], [
    ("El Villarreal le gana los derbis al *Valencia.", ("grito", dict(a="EL VILLARREAL", b="GANA LOS DERBIS", f="Villarreal"))),
    ("En Liga, *veintitrés a *diecisiete.",
     ("cuentas", dict(t="51 DERBIS DE LIGA", sub="DESDE 2000, UNO A UNO. LOS EMPATES, EN GRIS", a="Villarreal", b="Valencia", v="valencianos"))),
    ("Una ciudad de *cincuenta mil habitantes contra una de *ochocientos mil.",
     ("duelo", dict(a=("Villarreal", "50 MIL", "HABITANTES", "", 0), b=("Valencia", "800 MIL", "HABITANTES", "", 0)))),
    ("Si eres del Villarreal, sácalo en la próxima *cena.", ("fan", dict(t="SI ERES DEL VILLARREAL", b=["23", "¿Y vosotros?"], r="PARA LA CENA"))),
    GOL,
    ("¿Ligas ganadas desde que se enfrentan? El Villarreal, *ninguna. El Valencia, *dos.",
     ("duelo", dict(a=("Villarreal", "0", "LIGAS GANADAS", "DESDE 2000", 0), b=("Valencia", "2", "LIGAS GANADAS", "DESDE 2000", 0)))),
    ("Y el Villarreal sabe lo que es bajar a Segunda: *dos mil doce. El Valencia, en estos años, no.", ("dato", dict(s="EL VILLARREAL BAJÓ A SEGUNDA EN", n="2012", i="", f="Villarreal"))),
    ("Así que la próxima vez que alguien presuma de derbis, *pregúntale por las Ligas.", ("final", dict(a="¿PRESUMES", b="DE DERBIS?", c="¿Y LAS LIGAS?"))),
    ], "Derbis de Liga en Primera. Además, 11 empates.")

historia("lunes", "Los lunes al fútbol", ("¿QUIÉN JUEGA MEJOR", "LOS LUNES?", ["Ath Bilbao"]),
    "Nadie quiere jugar en lunes. Y a uno le sientan de maravilla.", ["AthleticClub", "Athletic", "SanMames"], [
    ("Nadie quiere jugar los *lunes.", ("grito", dict(a="NADIE QUIERE", b="JUGAR LOS LUNES"))),
    ("Y al que más le han tocado es al Athletic Club: *sesenta y dos desde mil novecientos noventa y cuatro.", ("dato", dict(s="PARTIDOS DE LIGA EN LUNES", n="62", i="EL QUE MÁS", f="Ath Bilbao"))),
    ("Si eres del Athletic Club, los *odias.", ("fan", dict(t="SI ERES DEL ATHLETIC", b=["Otro lunes…", "…y mañana, a currar"], r="LOS ODIAS"))),
    GOL,
    ("Los lunes, el Athletic Club saca *uno coma nueve puntos por partido. El resto de la semana, *uno coma cuatro.",
     ("duelo", dict(a=("LUNES", "1,9", "ATHLETIC", "PUNTOS POR PARTIDO", 0), b=("RESTO", "1,4", "ATHLETIC", "PUNTOS POR PARTIDO", 0)))),
    ("A ritmo de lunes, *setenta y dos puntos por temporada. De Champions.", ("dato", dict(s="ATHLETIC, A RITMO DE LUNES", n="72", i="PUNTOS POR TEMPORADA", f="Ath Bilbao"))),
    ("Así que la próxima vez que te pongan un lunes, *no te quejes.", ("final", dict(a="¿OTRA VEZ", b="EN LUNES?", c="NO TE QUEJES"))),
    ], "Partidos de Liga desde octubre de 1994.")

historia("punto", "17 Ligas contra 10", ("17 LIGAS", "CONTRA 10", [B, M]),
    "Paliza del Barça en títulos. Ahora suma los puntos de las 33 Ligas.", ["RealMadrid", "FCBarcelona", "ElClasico"], [
    ("Desde mil novecientos noventa y tres, el Barça ha ganado *diecisiete Ligas. El Madrid, *diez.",
     ("duelo", dict(a=(B, "17", "LIGAS GANADAS", "DESDE 1993", 0), b=(M, "10", "LIGAS GANADAS", "DESDE 1993", 0)))),
    ("Paliza. Si eres del Barça, *enmárcalo.", ("fan", dict(t="SI ERES DEL BARÇA", b=["Diecisiete", "A diez"], r="ENMÁRCALO"))),
    GOL,
    ("Suma los *puntos de esas treinta y tres Ligas, partido a partido.", ("pregunta", dict(a="¿Y SI SUMAS TODOS", b="LOS PUNTOS?"))),
    ("El Barça, *dos mil setecientos. El Madrid, *dos mil seiscientos cincuenta y nueve.",
     ("duelo", dict(a=(B, "2.700", "PUNTOS", "EN 33 LIGAS", 0), b=(M, "2.659", "PUNTOS", "EN 33 LIGAS", 0)))),
    ("*Cuarenta y un puntos en treinta y tres años.", ("dato", dict(s="DIFERENCIA EN 33 LIGAS", n="41", i="PUNTOS"))),
    ("Poco más de *uno por temporada.", ("dato", dict(s="DIFERENCIA POR TEMPORADA", n="1,2", i="PUNTOS"))),
    ("Así que la próxima vez que alguien te diga que no hay color, *dile que hay un punto.", ("final", dict(a="«NO HAY", b="COLOR»", c="HAY UN PUNTO"))),
    ], "De 1993/94 a 2025/26, con tres puntos por victoria en todas.")

historia("getafe", "El Getafe y las faltas", ("¿ES EL GETAFE", "EL QUE MÁS PEGA?", ["Getafe"]),
    "Cinco Ligas de nueve como el equipo que más faltas hace. Hubo un tiempo en que era justo al contrario.", ["GetafeCF", "Bordalas", "Arbitros"], [
    ("El Getafe es el que más *pega.", ("grito", dict(a="EL GETAFE ES EL", b="QUE MÁS PEGA", f="Getafe"))),
    ("Ha acabado primero en faltas en *cinco de las nueve últimas Ligas completas.", ("dato", dict(s="LIGAS COMO EL QUE MÁS FALTAS HACE", n="5", i="DE LAS 9 ÚLTIMAS", f="Getafe"))),
    ("Si tu equipo ha jugado allí, ya estás *asintiendo.", ("fan", dict(t="SI HAS JUGADO ALLÍ", b=["Mis tobillos…", "Aún me duelen"], r="ASIENTES"))),
    GOL,
    ("Temporada dos mil *siete, dos mil ocho.", ("ano", dict(de=26, a=7))),
    ("¿El equipo que más faltas recibió de toda la Liga? El *Getafe.", ("tabla", dict(t="FALTAS RECIBIDAS", p="POR PARTIDO, LALIGA 2007/08", v="recibidas_2007", d=["Getafe"], tapa=True))),
    ("¿Y cuántas hacía? Menos que *nadie, salvo el Barça.", ("tabla", dict(t="FALTAS COMETIDAS", p="POR PARTIDO, LALIGA 2007/08", v="faltas_2007", d=["Getafe"]))),
    ("Así que la próxima vez que alguien se queje de los tobillos, *pregúntale por los del Getafe.", ("final", dict(a="¿TE QUEJAS DE", b="TUS TOBILLOS?", c="¿Y LOS SUYOS?"))),
    ], "Primero en faltas cometidas por partido en 2017/18, 2018/19, 2019/20, 2023/24 y 2025/26.")

historia("tamudo", "El derbi de junio de 2007", ("¿IMPORTA EL DERBI", "BARÇA-ESPANYOL?", [B, "Espanol"]),
    "40 victorias a 4. Pero en 2007 al Espanyol le bastó con empatar.", ["FCBarcelona", "Espanyol", "Derbi"], [
    ("Derbis de Liga desde mil novecientos noventa y tres. El Barça ha ganado *cuarenta. El Espanyol, *cuatro.",
     ("duelo", dict(a=(B, "40", "DERBIS GANADOS", "DESDE 1993", 0), b=("Espanol", "4", "DERBIS GANADOS", "DESDE 1993", 0)))),
    ("Si eres del Barça, ni lo llamas *derbi.", ("fan", dict(t="SI ERES DEL BARÇA", b=["¿Derbi?", "¿Qué derbi?"], r="NI DERBI NI NADA"))),
    GOL,
    ("Nueve de junio de dos mil siete. Penúltima jornada. El Espanyol empata *a dos en el Camp Nou.",
     ("duelo", dict(a=(B, "2", "CAMP NOU", "", 0), b=("Espanol", "2", "PENÚLTIMA JORNADA", "", 0), p="9 DE JUNIO DE 2007", cues=((0, 0, 0), (0, 0, 0))))),
    ("El Barça acabó la Liga con *setenta y seis puntos. El Madrid, con *setenta y seis.",
     ("duelo", dict(a=(B, "76", "PUNTOS", "LIGA 2006/07", 0), b=(M, "76", "PUNTOS", "LIGA 2006/07", 0)))),
    ("¿Campeón? *El Madrid, por los dos partidos entre ellos.", ("lista", dict(t="CAMPEÓN: EL MADRID", p="POR LOS PARTIDOS ENTRE LOS DOS", f=[("Madrid – Barça", "2-0", M), ("Barça – Madrid", "3-3", B)], todas=True))),
    ("Así que la próxima vez que alguien te diga que ese derbi no importa, *recuérdale el de dos mil siete.", ("final", dict(a="«ESE DERBI", b="NO IMPORTA»", c="JUNIO DE 2007"))),
    ], "Derbis de Liga. Además, 16 empates.")

historia("ascendidos", "Recién ascendidos", ("¿CUÁNTO DURAN LOS", "RECIÉN ASCENDIDOS?", []),
    "Uno de cada tres baja al año siguiente. Otros acabaron en Europa.", ["Racing", "Deportivo", "MalagaCF"], [
    ("Subir a Primera es de *visita.", ("grito", dict(a="SUBIR A PRIMERA", b="ES DE VISITA"))),
    ("Desde mil novecientos noventa y cuatro han subido *noventa y siete equipos.", ("dato", dict(s="HAN SUBIDO A PRIMERA DESDE 1994", n="97", i="EQUIPOS"))),
    ("*Treinta y cuatro bajaron al año siguiente.",
     ("dato", dict(s="RECIÉN ASCENDIDOS QUE BAJARON AL AÑO SIGUIENTE", n="34", i="DE 97"))),
    ("Uno de cada *tres.", ("grito", dict(a="UNO", b="DE CADA TRES"))),
    ("Si tu equipo juega con uno, ya cuentas los tres *puntos.", ("fan", dict(t="SI TE TOCA UNO", b=["¿Recién subido?", "Tres puntos"], r="TRES PUNTOS"))),
    GOL,
    ("El *Betis, noventa y cinco: tercero. El *Celta, dos mil seis: sexto. El *Villarreal, dos mil catorce: sexto. El *Granada, dos mil veinte: séptimo.",
     ("lista", dict(t="RECIÉN ASCENDIDOS", p="Y A EUROPA", f=[("Betis 1994/95", "3.º", "Betis"), ("Celta 2005/06", "6.º", "Celta"), ("Villarreal 2013/14", "6.º", "Villarreal"), ("Granada 2019/20", "7.º", "Granada")]))),
    ("Acababan de subir. Y los cuatro, a *Europa.", ("grito", dict(a="DE SEGUNDA…", b="A EUROPA"))),
    ("Así que la próxima vez que alguien diga que el Racing, el Dépor o el Málaga están de paso, *dile que espere a mayo.", ("final", dict(a="¿DE PASO", b="POR PRIMERA?", c="ESPERA A MAYO"))),
    ], "Equipos que subieron entre 1994 y 2025.")

historia("vasco", "El derbi vasco", ("¿QUIÉN MANDA EN", "EL DERBI VASCO?", [S, "Ath Bilbao"]),
    "20 a 19. Ahora mira quién queda por encima en la tabla.", ["AthleticClub", "RealSociedad", "Derbi"], [
    ("El derbi vasco es de la *Real.", ("grito", dict(a="EL DERBI VASCO", b="ES DE LA REAL", f=S))),
    ("En Liga, desde mil novecientos noventa y tres, *veinte victorias. El Athletic, *diecinueve.",
     ("cuentas", dict(t="61 DERBIS DE LIGA", sub="DESDE 1993, UNO A UNO. LOS EMPATES, EN GRIS", a=S, b="Ath Bilbao", v="vascos"))),
    ("Por una. Pero si eres de la Real, te *vale.", ("fan", dict(t="SI ERES DE LA REAL", b=["Por una", "Una es una"], r="ME VALE"))),
    GOL,
    ("¿Y quién ha acabado más veces por encima en la *clasificación?", ("grito", dict(a="¿Y QUIÉN ACABA", b="POR ENCIMA?"))),
    ("El Athletic, *diecinueve. La Real, *once.",
     ("duelo", dict(a=("Ath Bilbao", "19", "LIGAS POR ENCIMA", "DE 30", 0), b=(S, "11", "LIGAS POR ENCIMA", "DE 30", 0)))),
    ("¿Y el resultado que más se repite? El empate: *veintidós.", ("dato", dict(s="EL RESULTADO QUE MÁS SE REPITE", n="22", i="EMPATES"))),
    ("Así que la próxima vez que alguien te diga que manda en el derbi vasco, *pregúntale por cuánto.", ("final", dict(a="«EL DERBI", b="ES NUESTRO»", c="¿POR CUÁNTO?"))),
    ], "Derbis de Liga en Primera, y las 30 Ligas en las que coincidieron.")

historia("gallego", "El derbi gallego", ("¿QUIÉN MANDA EN", "EL DERBI GALLEGO?", ["Celta", "La Coruna"]),
    "13 a 12 para el Celta. Ahora cuenta los goles. Y las Ligas.", ["Celta", "Deportivo", "ONosoDerbi"], [
    ("El derbi gallego es del *Celta.", ("grito", dict(a="EL DERBI GALLEGO", b="ES DEL CELTA", f="Celta"))),
    ("En Liga, desde mil novecientos noventa y tres, *trece victorias. El Dépor, *doce.",
     ("cuentas", dict(t="36 DERBIS DE LIGA", sub="DESDE 1993, UNO A UNO. LOS EMPATES, EN GRIS", a="Celta", b="La Coruna", v="gallegos"))),
    ("Si eres del Celta, con una te *sobra.", ("fan", dict(t="SI ERES DEL CELTA", b=["Trece", "Doce"], r="ME SOBRA"))),
    GOL,
    ("¿Goles? El Celta, *treinta y nueve. El Dépor, *cuarenta y cinco.", ("duelo", dict(a=("Celta", "39", "GOLES EN DERBIS", "DESDE 1993", 0), b=("La Coruna", "45", "GOLES EN DERBIS", "DESDE 1993", 0)))),
    ("¿Ligas? El Celta, *ninguna. El Dépor, *una: la del año dos mil.", ("duelo", dict(a=("Celta", "0", "LIGAS GANADAS", "", 0), b=("La Coruna", "1", "LIGAS GANADAS", "1999/2000", 0)))),
    ("Así que la próxima vez que alguien te diga que manda él, *háblale del año dos mil.", ("final", dict(a="«AQUÍ MANDA", b="EL CELTA»", c="¿Y EL 2000?"))),
    ], "Derbis de Liga en Primera. Además, 11 empates.")

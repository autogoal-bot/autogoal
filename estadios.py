"""
Estadios de los equipos de LaLiga 2026-27.
Dato fijo por equipo. El Betis juega en La Cartuja mientras duren las obras del
Villamarin: no vuelve antes de 2028.
Las claves coinciden con el nombre completo de football-data.org.
"""

ESTADIOS = {
    "Real Madrid CF":                  "Santiago Bernabéu",
    "FC Barcelona":                    "Spotify Camp Nou",
    "Club Atletico de Madrid":         "Riyadh Air Metropolitano",
    "Athletic Club":                   "San Mamés",
    "Real Sociedad de Futbol":         "Reale Arena",
    "Real Betis Balompie":             "La Cartuja",
    "Villarreal CF":                   "Estadio de la Cerámica",
    "Sevilla FC":                      "Ramón Sánchez-Pizjuán",
    "Valencia CF":                     "Mestalla",
    "Getafe CF":                       "Coliseum",
    "RC Celta de Vigo":                "Balaídos",
    "CA Osasuna":                      "El Sadar",
    "Rayo Vallecano de Madrid":        "Estadio de Vallecas",
    "Deportivo Alaves":                "Mendizorroza",
    "RCD Espanyol de Barcelona":       "RCDE Stadium",
    "Elche CF":                        "Martínez Valero",
    "Levante UD":                      "Ciutat de València",
    "Malaga CF":                       "La Rosaleda",
    "RC Deportivo La Coruna":          "Riazor",
    "Real Racing Club de Santander":   "El Sardinero",
}


def get_estadio(nombre_equipo):
    """Devuelve el estadio del equipo local, o cadena vacia si no se encuentra."""
    return ESTADIOS.get(nombre_equipo, "")

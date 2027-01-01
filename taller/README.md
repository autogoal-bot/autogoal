# El taller de "El autogol"

Aquí se hacen los Reels con voz. El bot no usa nada de esta carpeta: solo publica lo que hay en la rama `cola`.

Los guiones nuevos se escriben en la rama `taller`, sin tocar `main`.

## Hacer un vídeo nuevo

1. `python baja_datos.py` — baja o actualiza los partidos (faltas, tarjetas, tiros, goles al descanso) desde 1993.
2. Buscar la historia en los datos y escribirla en `historias.py`. El `*` marca la palabra en la que aparece la cifra.
3. Añadir a `COMPRUEBA`, en `valores.py`, cada cifra que diga la voz, y pasar `python valores.py`. Si algo no cuadra, el vídeo no se monta.
4. La voz, en GitHub y en paralelo (unos 5 minutos): subir `historias.py` a la rama `taller` y `gh workflow run voces.yml --ref taller -f claves="CLAVE CLAVE"`. Los audios quedan como artefactos `voz-CLAVE`; se dejan en `voces/`. En local, `python locuta.py CLAVE` (unos 4 minutos cada uno).
5. `python monta.py prepara CLAVE` — quita silencios, sincroniza y transcribe la voz para ver si se ha equivocado. Por debajo de 0,95 de parecido, o si cambia un nombre o una cifra, repetir con otra semilla (`CLAVE:8`). No deben caer ni nombres ni cifras: la voz dice "Athletic" casi como "Atleti", así que se escribe "Athletic Club".
   Cada martes, pasar `valores.py` con los datos nuevos para todo lo que está en la cola: un partido puede cambiar una cifra.
6. `python monta.py fotos CLAVE` — hoja con los momentos clave, para mirarla. Y `python quieto.py CLAVE`, que avisa de los ratos en que la pantalla no se mueve.
7. `python monta.py video CLAVE` — vídeo, portada y texto en `sale/`.
8. `python encola.py CLAVE,desde=2027-01-18,hasta=2027-01-24` — a la cola. Las fechas son opcionales; poner `hasta` si usa datos de esta temporada.

## Cómo es un guion

- Una afición se frota las manos con un dato → "Y ahora… ¡el autogol!" → el mismo asunto, al revés → un remate de una frase.
- De 75 a 115 palabras (de 25 a 37 segundos). Frases cortas. Cifras en letra, que es como mejor las lee la voz.
- **Nada vacío ni quieto.** De una cifra a la siguiente, unos 3 segundos como mucho. Si una frase tarda más en llegar a la suya, se parte en dos escenas: el audio no cambia. Mientras la voz llega, la cifra gira como en un marcador (`dato` y `duelo` lo hacen solos). El 1 de enero de 2027 se corrigieron así los 19 primeros: en 10, la pantalla se quedaba casi vacía en el segundo 2 o 3.
- **Dato y contradato. Nunca acusar a un árbitro, a un club ni a una persona.**
- Nunca pedir que compartan, comenten, etiqueten o guarden: Instagram deja de recomendarlo. Una pregunta abierta sí vale.
- Sin escudos ni caras.
- Si el dato es de esta temporada, decir hasta qué jornada llega.

## Retocar la imagen de un vídeo ya hecho

Las voces terminadas están en `voces_listas/` (audio comprimido y el segundo de cada palabra). Con ellas no hace falta volver a grabar ni `prepara`:

```
mkdir -p voces && cp voces_listas/CLAVE_fin.json voces/ && ffmpeg -i voces_listas/CLAVE_fin.opus -ar 48000 -ac 1 voces/CLAVE_fin.wav
```

Después, `monta.py video CLAVE` y `encola.py`, repitiendo las fechas `desde` y `hasta` que tuviera en `cola.json`.

## Instalarlo de cero

```
python3 -m venv v && v/bin/pip install pillow numpy soundfile faster-whisper imageio imageio-ffmpeg python-dotenv requests
uv venv -p 3.12 vq && uv pip install -p vq/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu "torch==2.8.0+cpu" "torchaudio==2.8.0+cpu" qwen-tts==0.1.1 soundfile==0.14.0 librosa==1.0.1
```

`locuta.py` va con `vq/bin/python` y necesita unos 6 GB de memoria; el resto, con `v/bin/python` y ffmpeg.

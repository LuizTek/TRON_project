import tkinter as tk
from tkinter import messagebox
import random
import os
import time

try:
    import pygame
    pygame_available = True
except Exception:
    pygame_available = False

# Archivo de puntajes y música
SCORES_FILE = os.path.join(os.path.dirname(__file__), "scores.txt")
MUSIC_FILE = os.path.join(os.path.dirname(__file__), "8-bit-heaven-26287.mp3")

# Ventanas principales como variables globales
ventana_principal = None
ventana_configuracion = None
ventana_juego = None
ventana_skin = None

# Canvas y borde
canvas = None
_border_id = None

# Configuración visual / jugable
TAM = 24
CONTORNO_CABEZA = "white"
COLOR_JUGADOR = "blue"
COLOR_BOT1 = "#ff9999"
COLOR_BOT2 = "#ff6666"
COLOR_BOT3 = "#ff3333"
COLOR_ESTELA_JUGADOR = "blue"
LONGITUD_ESTELA = 25  # tamaño máximo de la estela

intervalo_ms = 120
MIN_INTERVALO = 30

# Estado del juego y puntuación global 
corriendo = False
puntuacion = 0
tiempo_inicio = None

# Entidades 
jugador = None
bot1 = None
bot2 = None
bot3 = None

# Widgets / sonido
label_puntos = None
sonido_var = None
music_volume = 0.5  # 0.0 .. 1.0

# Geometría inicial de la ventana principal
MAIN_GEOMETRY = "900x600"

# ------------------------------------------------------------------
# FUNCIONES
# ------------------------------------------------------------------

# -----------------------------------------------------------
# Dirección y Movimiento
# -----------------------------------------------------------
def delta_para(d): # Devuelve el delta x,y para una dirección dada
    if d == "Up":
        return (0, -TAM) # TAM es el tamaño del bloque
    if d == "Down":
        return (0, TAM)
    if d == "Left":
        return (-TAM, 0)
    return (TAM, 0)  # Right por defecto

def direccion_aleatoria(): # Retorna una dirección aleatoria.
    r = random.randrange(4)
    if r == 0:
        return "Up"
    if r == 1:
        return "Down"
    if r == 2:
        return "Left"
    return "Right"

def wrap_coords(ent): # Reaparece la entidad por el lado opuesto si sale del canvas.
    w = canvas.winfo_width()
    h = canvas.winfo_height()
    if w <= 0 or h <= 0:
        return
    if ent["x"] + TAM > w: # si se pasa del borde derecho
        ent["x"] = 0
    elif ent["x"] < 0:
        ent["x"] = (w // TAM) * TAM - TAM # Alinea al grid, el grid es el tamaño TAM 
        if ent["x"] < 0:
            ent["x"] = 0
    if ent["y"] + TAM > h: # si se pasa del borde inferior
        ent["y"] = 0 # Reaparece por arriba
    elif ent["y"] < 0: # si es menor a 0
        ent["y"] = (h // TAM) * TAM - TAM # Alinea al grid
        if ent["y"] < 0: # si sigue siendo menor a 0
            ent["y"] = 0 # Reaparece por arriba

def posible_cambio_direccion(ent): # IA simple para los bots
    if not ent["alive"]:
        return # no cambia si está muerto
    if random.random() < 0.2:
        nuevo = direccion_aleatoria() # elige una nueva dirección al azar
        if not ((ent["dir"] == "Left" and nuevo == "Right") or
                (ent["dir"] == "Right" and nuevo == "Left") or
                (ent["dir"] == "Up" and nuevo == "Down") or
                (ent["dir"] == "Down" and nuevo == "Up")):
            ent["dir"] = nuevo

def cambiar_direccion(event): # Cambia la dirección del jugador
    global corriendo
    if not corriendo:
        return
    nuevo = event.keysym
    if not (nuevo == "Up" or nuevo == "Down" or nuevo == "Left" or nuevo == "Right"):
        return
    if nuevo == "Left" and jugador["dir"] == "Right": # dir es la dirección actual
        return
    if nuevo == "Right" and jugador["dir"] == "Left":
        return
    if nuevo == "Up" and jugador["dir"] == "Down":
        return
    if nuevo == "Down" and jugador["dir"] == "Up":
        return
    jugador["dir"] = nuevo

# -----------------------------------------------------------
# Ciclo de Juego y Movimiento
# -----------------------------------------------------------
def mover_jugador(): # Mueve al jugador
    if not jugador["alive"]:
        return
    anadir_trail_a(jugador, jugador["x"], jugador["y"]) # añade la posición actual a la estela
    dx, dy = delta_para(jugador["dir"]) # obtiene el delta x,y para la dirección actual
    jugador["x"] += dx
    jugador["y"] += dy
    wrap_coords(jugador) # reaparece si sale del canvas
    if jugador["head_id"] is not None:
        try:
            canvas.coords(jugador["head_id"], jugador["x"], jugador["y"], jugador["x"] + TAM, jugador["y"] + TAM) # actualiza la posición gráfica
        except Exception: # si falla, asume que la cabeza fue eliminada
            jugador["head_id"] = None
    else:
        try:
            jugador["head_id"] = canvas.create_rectangle(jugador["x"], jugador["y"], jugador["x"] + TAM, jugador["y"] + TAM, fill=jugador["color"], outline=CONTORNO_CABEZA)
        except Exception:
            jugador["head_id"] = None
    if verifica_colision_con_todas_estelas(jugador): # verifica colisión
        manejar_muerte(jugador) # maneja la muerte

def mover_bot1(): # Mueve al bot1
    posible_cambio_direccion(bot1)
    if not bot1["alive"]: # si está muerto, no se mueve
        return
    anadir_trail_a(bot1, bot1["x"], bot1["y"]) # añade la posición actual a la estela
    dx, dy = delta_para(bot1["dir"])
    bot1["x"] += dx
    bot1["y"] += dy
    wrap_coords(bot1)
    if bot1["head_id"] is not None: # si la cabeza gráfica existe
        try:
            canvas.coords(bot1["head_id"], bot1["x"], bot1["y"], bot1["x"] + TAM, bot1["y"] + TAM)
        except Exception:
            bot1["head_id"] = None
    else:
        try:
            bot1["head_id"] = canvas.create_rectangle(bot1["x"], bot1["y"], bot1["x"] + TAM, bot1["y"] + TAM, fill=bot1["color"], outline=CONTORNO_CABEZA) # crea la cabeza gráfica
        except Exception:
            bot1["head_id"] = None # si falla, la cabeza es None
    if verifica_colision_con_todas_estelas(bot1):
        manejar_muerte(bot1)

def mover_bot2():
    posible_cambio_direccion(bot2)
    if not bot2["alive"]:
        return
    anadir_trail_a(bot2, bot2["x"], bot2["y"])
    dx, dy = delta_para(bot2["dir"])
    bot2["x"] += dx
    bot2["y"] += dy
    wrap_coords(bot2)
    if bot2["head_id"] is not None:
        try:
            canvas.coords(bot2["head_id"], bot2["x"], bot2["y"], bot2["x"] + TAM, bot2["y"] + TAM)
        except Exception:
            bot2["head_id"] = None
    else:
        try:
            bot2["head_id"] = canvas.create_rectangle(bot2["x"], bot2["y"], bot2["x"] + TAM, bot2["y"] + TAM, fill=bot2["color"], outline=CONTORNO_CABEZA)
        except Exception:
            bot2["head_id"] = None
    if verifica_colision_con_todas_estelas(bot2):
        manejar_muerte(bot2)

def mover_bot3():
    posible_cambio_direccion(bot3)
    if not bot3["alive"]:
        return
    anadir_trail_a(bot3, bot3["x"], bot3["y"])
    dx, dy = delta_para(bot3["dir"])
    bot3["x"] += dx
    bot3["y"] += dy
    wrap_coords(bot3)
    if bot3["head_id"] is not None:
        try:
            canvas.coords(bot3["head_id"], bot3["x"], bot3["y"], bot3["x"] + TAM, bot3["y"] + TAM)
        except Exception:
            bot3["head_id"] = None
    else:
        try:
            bot3["head_id"] = canvas.create_rectangle(bot3["x"], bot3["y"], bot3["x"] + TAM, bot3["y"] + TAM, fill=bot3["color"], outline=CONTORNO_CABEZA)
        except Exception:
            bot3["head_id"] = None
    if verifica_colision_con_todas_estelas(bot3):
        manejar_muerte(bot3)

def aumentar_velocidad(): # Aumenta la velocidad del juego
    global intervalo_ms
    try:
        nuevo = max(MIN_INTERVALO, int(intervalo_ms * 0.9)) # reduce el intervalo en un 10%
        intervalo_ms = nuevo
    except Exception:
        pass

def mover_tick(): # Loop principal: mueve entidades y reprograma el siguiente tick. El tick es la unidad de tiempo del juego.
    global corriendo
    if not corriendo:
        try:
            ventana_juego.after(intervalo_ms, mover_tick) # sigue llamando a sí mismo para mantener el loop
        except Exception:
            pass
        return
    try:
        mover_jugador()
        mover_bot1()
        mover_bot2()
        mover_bot3()
    except Exception:
        pass
    try:
        ventana_juego.after(intervalo_ms, mover_tick) # reprograma el siguiente tick
    except Exception:
        pass

def iniciar_partida():
    global corriendo, intervalo_ms, puntuacion, tiempo_inicio
    if corriendo: # si ya está corriendo
        return # ya está corriendo
    intervalo_ms = 120
    puntuacion = 0
    tiempo_inicio = time.time() # marca el tiempo de inicio
    actualizar_puntuacion()
    crear_entidades()
    canvas.delete("all") # limpia el canvas
    dibujar_borde_canvas(None) # redibuja el borde
    dibujar_cabezas_vista_previa() 
    corriendo = True # marca como corriendo
    ventana_juego.focus_set() # foco en la ventana del juego
    toggle_music() 

# -----------------------------------------------------------
# Estelas y Colisiones
# -----------------------------------------------------------
def crear_nodo_trail(x, y, tid): # Crea un nodo para la lista enlazada de estela. Un nodo es un diccionario con x,y,id,next
    return {"x": x, "y": y, "id": tid, "next": None}

def anadir_trail_a(ent, x, y): # Añade un nodo de estela al final; mantiene count y recorta si es necesario.
    tid = None
    try:
        tid = canvas.create_rectangle(x, y, x + TAM, y + TAM, fill=(ent["color"] if ent["name"] != "player" else COLOR_ESTELA_JUGADOR), outline="") # dibuja el nodo en el canvas
    except Exception:
        tid = None
    nodo = crear_nodo_trail(x, y, tid)
    if ent["trail_first"] is None: # si no hay nodos aún
        ent["trail_first"] = nodo # si es el primer nodo, asigna a trail_first
        ent["trail_last"] = nodo # también es el último
    else:
        try:
            ent["trail_last"]["next"] = nodo # añade al final de la lista enlazada
        except Exception:
            pass
        ent["trail_last"] = nodo
    ent["trail_count"] += 1
    trim_trail(ent)

def trim_trail(ent): # Recorta la estela desde el inicio hasta mantener LONGITUD_ESTELA.    
    if ent["trail_count"] <= LONGITUD_ESTELA: # si no excede la longitud máxima
        return # no hace nada
    first = ent["trail_first"] # obtiene el primer nodo
    if first is None:
        ent["trail_count"] = 0 # si no hay nodos, resetea el contador
        ent["trail_last"] = None # también es None
        return
    try:
        if first.get("id") is not None: # elimina el gráfico del canvas
            canvas.delete(first["id"])
    except Exception:
        pass
    ent["trail_first"] = first.get("next")
    ent["trail_count"] -= 1
    trim_trail(ent)

def limpiar_trail_ent(ent): # Borra todos los nodos (y gráficos) de la estela.
    def clear_rec(n): # función recursiva para limpiar nodos
        if n is None:
            return
        try:
            if n.get("id") is not None: # elimina el gráfico del canvas
                canvas.delete(n["id"])
        except Exception:
            pass
        clear_rec(n.get("next")) # llama recursivamente al siguiente nodo
    clear_rec(ent["trail_first"]) # inicia la limpieza desde el primer nodo
    ent["trail_first"] = None
    ent["trail_last"] = None
    ent["trail_count"] = 0

def nodo_coincide(nodo, hx, hy): # Revisa si existe un nodo en (hx,hy).
    if nodo is None:
        return False
    if nodo["x"] == hx and nodo["y"] == hy: # coincide
        return True # encontrado
    return nodo_coincide(nodo.get("next"), hx, hy) # revisa el siguiente nodo

def verifica_colision_con_todas_estelas(ent): # Verifica colisiones con todas las estelas
    hx = ent["x"]; hy = ent["y"]
    if nodo_coincide(jugador["trail_first"], hx, hy): # verifica con la estela del jugador
        return True
    if nodo_coincide(bot1["trail_first"], hx, hy): # verifica con la estela del bot1
        return True
    if nodo_coincide(bot2["trail_first"], hx, hy): # verifica con la estela del bot2
        return True
    if nodo_coincide(bot3["trail_first"], hx, hy): # verifica con la estela del bot3
        return True
    return False

def colision_con_estela_jugador(ent): # Verifica colisión con la estela del jugador
    hx = ent["x"]; hy = ent["y"]
    return nodo_coincide(jugador["trail_first"], hx, hy) # verifica con la estela del jugador

# -----------------------------------------------------------
# Entidades y Estado
# -----------------------------------------------------------
def crear_entidades(): # Inicializa jugador y bots con estelas vacías.
    global jugador, bot1, bot2, bot3
    jugador = {
        "name": "player", "color": COLOR_JUGADOR, # color actual del jugador
        "x": 6 * TAM, "y": 4 * TAM,
        "dir": "Right", "head_id": None,
        "trail_first": None, "trail_last": None, "trail_count": 0,
        "alive": True
    }
    bot1 = {
        "name": "bot1", "color": COLOR_BOT1, 
        "x": 20 * TAM, "y": 4 * TAM,
        "dir": direccion_aleatoria(), "head_id": None, # dirección aleatoria inicial
        "trail_first": None, "trail_last": None, "trail_count": 0,
        "alive": True
    }
    bot2 = {
        "name": "bot2", "color": COLOR_BOT2,
        "x": 6 * TAM, "y": 12 * TAM,
        "dir": direccion_aleatoria(), "head_id": None,
        "trail_first": None, "trail_last": None, "trail_count": 0, # contador de nodos en la estela
        "alive": True
    }
    bot3 = {
        "name": "bot3", "color": COLOR_BOT3,
        "x": 20 * TAM, "y": 12 * TAM,
        "dir": direccion_aleatoria(), "head_id": None,
        "trail_first": None, "trail_last": None, "trail_count": 0,
        "alive": True
    }

def respawn(ent, sx, sy): # Reposiciona la entidad, suma puntos si es bot.
    limpiar_trail_ent(ent)
    ent["x"] = sx
    ent["y"] = sy
    ent["dir"] = direccion_aleatoria()
    ent["alive"] = True
    try:
        if ent["head_id"]:
            canvas.delete(ent["head_id"]) # elimina la cabeza gráfica anterior
    except Exception:
        pass
    try:
        ent["head_id"] = canvas.create_rectangle(ent["x"], ent["y"], ent["x"] + TAM, ent["y"] + TAM, fill=ent["color"], outline=CONTORNO_CABEZA) # crea la nueva cabeza gráfica
    except Exception:
        ent["head_id"] = None
    if ent["name"] != "player":
        incrementar_puntuacion(5)  # recompensa al respawnear

def manejar_muerte(ent): # Gestiona la muerte de la entidad: si el jugador muere, termina la partida; si es un bot, respawnea.
    global corriendo, tiempo_inicio, puntuacion
    ent["alive"] = False
    try:
        if ent["head_id"]: # elimina la cabeza gráfica
            canvas.delete(ent["head_id"]) # elimina la cabeza gráfica
    except Exception:
        pass
    ent["head_id"] = None
    if ent["name"] == "player":
        # calcula duración y premio por tiempo
        elapsed = 0.0
        try:
            if tiempo_inicio is not None: # calcula el tiempo transcurrido
                elapsed = time.time() - tiempo_inicio
        except Exception:
            elapsed = 0.0
        segundos = int(elapsed)
        bonus_por_tiempo = segundos * 2  # +2 pts por segundo
        try:
            incrementar_puntuacion(bonus_por_tiempo) # añade puntos por tiempo
        except Exception:
            puntuacion += bonus_por_tiempo
            actualizar_puntuacion()
        try:
            guardar_puntaje(puntuacion) # guarda el puntaje
        except Exception:
            pass
        corriendo = False
        try:
            mins, secs = divmod(segundos, 60) 
            formatted = f"{mins:02d}:{secs:02d}" # formatea como MM:SS
            messagebox.showinfo("Game Over", f"Puntos totales: {puntuacion}\nDuración: {formatted}\n(+{bonus_por_tiempo} pts por tiempo)") # muestra mensaje de game over
        except Exception:
            try:
                messagebox.showinfo("Game Over", f"Puntos totales: {puntuacion}") # muestra mensaje de game over
            except Exception:
                pass
        tiempo_inicio = None # resetea el tiempo de inicio
        return
    # bot muerto
    try:
        if colision_con_estela_jugador(ent):
            incrementar_puntuacion(25)
    except Exception:
        pass
    aumentar_velocidad()
    if ent["name"] == "bot1":
        ventana_juego.after(1000, lambda: respawn(ent, 20 * TAM, 4 * TAM)) # respawnea después de 1 segundo
    elif ent["name"] == "bot2":
        ventana_juego.after(1000, lambda: respawn(ent, 6 * TAM, 12 * TAM)) # respawnea después de 1 segundo
    elif ent["name"] == "bot3":
        ventana_juego.after(1000, lambda: respawn(ent, 20 * TAM, 12 * TAM)) # respawnea después de 1 segundo

# -----------------------------------------------------------
# Música y Sonido (pygame)
# -----------------------------------------------------------
def _init_music(): # Inicializa la música si pygame está disponible con la intencion de si no está pygame disponible no intentar reproducir música
    global pygame_available
    if not pygame_available:
        return
    try:
        pygame.mixer.init()
    except Exception:
        pygame_available = False

def play_music_loop(): # Reproduce la música en bucle
    if not pygame_available or sonido_var is None or not sonido_var.get():
        return
    try:
        if os.path.exists(MUSIC_FILE):
            try:
                pygame.mixer.music.load(MUSIC_FILE)
                pygame.mixer.music.set_volume(music_volume)
                pygame.mixer.music.play(-1)
            except Exception:
                pass
    except Exception:
        pass

def parar_musica(): # Detiene la reproducción de música.
    if not pygame_available:
        return
    try:
        pygame.mixer.music.stop()
    except Exception:
        pass

def toggle_music(): # Activa o desactiva la música según sonido_var.
    try:
        if sonido_var is None:
            return
        if sonido_var.get():
            play_music_loop()
        else:
            parar_musica()
    except Exception:
        pass

def set_music_volume(v): # Ajusta el volumen de la música.
    global music_volume
    try:
        vol = float(v)
        if vol < 0.0:
            vol = 0.0
        if vol > 1.0:
            vol = 1.0
        music_volume = vol
        if pygame_available:
            try:
                pygame.mixer.music.set_volume(music_volume) # ajusta el volumen
            except Exception:
                pass
    except Exception:
        pass

# -----------------------------------------------------------
# Puntajes
# -----------------------------------------------------------
def guardar_puntaje(valor): # Guarda un puntaje en el archivo
    try:
        with open(SCORES_FILE, "a", encoding="utf-8") as f:
            f.write(str(int(valor)) + "\n") # escribe el puntaje como entero
    except Exception:
        pass

def _leer_texto_completo(): # Lee y devuelve todo el contenido del archivo de puntajes.
    try:
        if not os.path.exists(SCORES_FILE): # si no existe el archivo
            return "" # devuelve cadena vacía
        with open(SCORES_FILE, "r", encoding="utf-8") as f: # abre el archivo en modo lectura
            return f.read() # lee y devuelve todo el contenido
    except Exception:
        return ""

def cargar_top3_desde_texto(): # Carga los 3 mejores puntajes desde el archivo de texto.
    s = _leer_texto_completo()
    top1 = 0
    top2 = 0
    top3 = 0
    def parse_rec(idx):
        nonlocal top1, top2, top3
        if idx >= len(s): 
            return
        nl = s.find("\n", idx) # find es para buscar el siguiente salto de línea
        if nl == -1: 
            part = s[idx:].strip() # strip es para eliminar espacios en blanco 
            next_idx = len(s)
        else:
            part = s[idx:nl].strip()
            next_idx = nl + 1
        try:
            v = int(part)
            if v > top1:
                top3 = top2
                top2 = top1
                top1 = v
            elif v > top2:
                top3 = top2
                top2 = v
            elif v > top3:
                top3 = v
        except Exception:
            pass
        parse_rec(next_idx)
    parse_rec(0)
    return (top1, top2, top3)

def abrir_ventana_puntajes(): # Muestra ventana con los 3 mejores puntajes.
    t1, t2, t3 = cargar_top3_desde_texto()
    v = tk.Toplevel()
    v.title("Puntajes - Top 3")
    v.geometry("800x600")
    v.state('zoomed')
    frame = tk.Frame(v, bg="#f0f0f0")
    frame.pack(expand=True, fill="both")
    tk.Label(frame, text="Mejores Puntajes", font=("Arial", 20, "bold"), bg="#f0f0f0").pack(pady=12)
    tk.Label(frame, text=f"1.  {t1}", font=("Arial", 18), bg="#f0f0f0").pack(pady=6)
    tk.Label(frame, text=f"2.  {t2}", font=("Arial", 18), bg="#f0f0f0").pack(pady=6)
    tk.Label(frame, text=f"3.  {t3}", font=("Arial", 18), bg="#f0f0f0").pack(pady=6)
    def volver_puntajes():
        try:
            v.destroy()
        except Exception:
            pass
    tk.Button(frame, text="Volver", command=volver_puntajes).pack(pady=12)

# -----------------------------------------------------------
# Interfaz Gráfica (Tkinter) / Helpers
# -----------------------------------------------------------
def dibujar_borde_canvas(event): # Redibuja el borde blanco del canvas.
    global _border_id
    try:
        if _border_id is not None and canvas is not None: # elimina el borde anterior
            canvas.delete(_border_id)
    except Exception:
        pass
    try:
        w = canvas.winfo_width()
        h = canvas.winfo_height()
        _border_id = canvas.create_rectangle(0, 0, w, h, outline="white", width=4)
        canvas.tag_lower(_border_id)
    except Exception:
        _border_id = None

def dibujar_cabezas_vista_previa(): # Dibuja las cuatro cabezas (jugador + 3 bots) en el canvas.
    def dib(ent):
        try:
            ent["head_id"] = canvas.create_rectangle(ent["x"], ent["y"], ent["x"] + TAM, ent["y"] + TAM, fill=ent["color"], outline=CONTORNO_CABEZA) # dibuja la cabeza gráfica
        except Exception:
            ent["head_id"] = None
    dib(jugador); dib(bot1); dib(bot2); dib(bot3)

def actualizar_puntuacion(): # Actualiza label_puntos en el panel lateral.
    global label_puntos, puntuacion
    if label_puntos is not None:
        try:
            label_puntos.config(text=str(puntuacion)) # actualiza el texto del label
        except Exception:
            pass

def incrementar_puntuacion(v): # Incrementa la puntuación del jugador.
    global puntuacion
    puntuacion += v
    actualizar_puntuacion()

def actualizar_color_jugador(nuevo_color): # Actualiza color de cabeza y estela del jugador (y nodos existentes).
    global COLOR_JUGADOR, COLOR_ESTELA_JUGADOR, jugador
    COLOR_JUGADOR = nuevo_color
    COLOR_ESTELA_JUGADOR = nuevo_color
    try:
        if jugador is not None:
            jugador["color"] = COLOR_JUGADOR
            if jugador.get("head_id") is not None:
                try:
                    canvas.itemconfig(jugador["head_id"], fill=COLOR_JUGADOR)
                except Exception:
                    pass
            def act_rec(n): # función para actualizar nodos de estela
                if n is None:
                    return
                try:
                    if n.get("id") is not None: # actualiza el color del nodo
                        canvas.itemconfig(n["id"], fill=COLOR_ESTELA_JUGADOR)
                except Exception:
                    pass
                act_rec(n.get("next"))
            try:
                act_rec(jugador.get("trail_first"))
            except Exception:
                pass
    except Exception:
        pass

# -----------------------------------------------------------
# Ventanas y Navegación
# -----------------------------------------------------------
def abrir_ventana_skin(): # Ventana para seleccionar skin (colores) del jugador.
    global ventana_skin
    ventana_configuracion.withdraw()
    ventana_skin = tk.Toplevel()
    ventana_skin.title("Cambiar Skin")
    ventana_skin.geometry("800x600")
    ventana_skin.state('zoomed')
    frame = tk.Frame(ventana_skin, bg="#f7f7f7")
    frame.pack(expand=True, fill='both', padx=12, pady=12)
    tk.Label(frame, text="Color del jugador", font=("Arial", 16, "bold"), bg="#f7f7f7").pack(pady=(6,12))
    tk.Button(frame, text="Morado", width=20, bg="#9C27B0", fg="white", command=lambda: actualizar_color_jugador("#9C27B0")).pack(pady=6)
    tk.Button(frame, text="Verde", width=20, bg="#4CAF50", fg="white", command=lambda: actualizar_color_jugador("#4CAF50")).pack(pady=6)
    tk.Button(frame, text="Celeste", width=20, bg="#00BCD4", fg="white", command=lambda: actualizar_color_jugador("#00BCD4")).pack(pady=6)
    tk.Button(frame, text="Blanco", width=20, bg="white", fg="black", command=lambda: actualizar_color_jugador("white")).pack(pady=6)
    tk.Button(frame, text="Azul", width=20, bg="blue", fg="white", command=lambda: actualizar_color_jugador("blue")).pack(pady=6)
    def cerrar_skin():
        try:
            ventana_skin.destroy()
        except Exception:
            pass
        ventana_configuracion.deiconify()
    tk.Button(frame, text="Volver", command=cerrar_skin).pack(pady=(12,0))

def abrir_ventana_volumen(): # Ventana con escala para ajustar volumen de la música.
    ventana_configuracion.withdraw()
    v = tk.Toplevel()
    v.title("Volumen de la música")
    v.geometry("600x200")
    v.state('zoomed')
    frame = tk.Frame(v, bg="#f7f7f7")
    frame.pack(expand=True, fill='both', padx=20, pady=20)
    tk.Label(frame, text="Ajustar volumen (0-100%)", font=("Arial", 16), bg="#f7f7f7").pack(pady=10)
    escala = tk.Scale(frame, from_=0, to=100, orient='horizontal', length=600,
                      command=lambda val: set_music_volume(float(val)/100.0))
    try:
        escala.set(int(music_volume * 100)) # Ajusta la escala al volumen actual.
    except Exception:
        escala.set(50)
    escala.pack(pady=10)
    def cerrar_volumen(): # Cierra la ventana de volumen y vuelve a configuración.
        try:
            v.destroy()
        except Exception:
            pass
        ventana_configuracion.deiconify()
    tk.Button(frame, text="Volver", command=cerrar_volumen).pack(pady=12)

def abrir_ventana_juego(): # Crea la ventana del juego con canvas y panel lateral.
    global ventana_juego, canvas, _border_id, corriendo, label_puntos, MAIN_GEOMETRY
    try:
        MAIN_GEOMETRY = ventana_principal.geometry()
    except Exception:
        pass
    ventana_principal.withdraw()
    ventana_juego = tk.Toplevel()
    ventana_juego.title("Juego")
    ventana_juego.geometry("1024x768")
    ventana_juego.state('zoomed')

    contenedor = tk.Frame(ventana_juego, bg="#111")
    contenedor.pack(expand=True, fill='both')

    panel_lateral = tk.Frame(contenedor, width=240, bg="#111")
    panel_lateral.pack(side='right', fill='y')

    canvas = tk.Canvas(contenedor, bg="black", highlightthickness=0)
    canvas.pack(side='left', expand=True, fill='both')
    canvas.bind("<Configure>", dibujar_borde_canvas) # redibuja el borde al cambiar tamaño

    etiqueta_titulo = tk.Label(panel_lateral, text="Puntos", font=("Arial", 20, "bold"), bg="#111", fg="white")
    etiqueta_titulo.pack(pady=(20,10))

    label_puntos = tk.Label(panel_lateral, text="0", font=("Arial", 36, "bold"), bg="#111", fg="#00ffcc")
    label_puntos.pack(pady=(0,20))

    boton_start = tk.Button(panel_lateral, text="Start", font=("Arial", 14), width=14, command=iniciar_partida)
    boton_start.pack(pady=6)

    def cerrar_juego(): # Cierra la ventana del juego y vuelve al menú principal.
        global corriendo
        corriendo = False
        try:
            ventana_juego.destroy()
        except Exception:
            pass
        try:
            ventana_principal.deiconify()
            try:
                ventana_principal.state('zoomed')
            except Exception:
                pass
        except Exception:
            pass

    boton_salir_juego = tk.Button(panel_lateral, text="Salir", font=("Arial", 14), width=14, bg="#f44336", fg="white", command=cerrar_juego)
    boton_salir_juego.pack(pady=6)

    ventana_juego.bind("<Up>", cambiar_direccion)
    ventana_juego.bind("<Down>", cambiar_direccion)
    ventana_juego.bind("<Left>", cambiar_direccion)
    ventana_juego.bind("<Right>", cambiar_direccion)

    crear_entidades()
    dibujar_cabezas_vista_previa()
    dibujar_borde_canvas(None)
    mover_tick()

def abrir_configuracion(): # Muestra la ventana de configuraciones.
    ventana_principal.withdraw()
    ventana_configuracion.deiconify()

def volver_al_menu(): # Vuelve a la ventana principal desde configuraciones.
    ventana_configuracion.withdraw()
    try:
        ventana_principal.deiconify()
        ventana_principal.geometry(MAIN_GEOMETRY)
    except Exception:
        pass

def crear_ventana_principal(): # Crea la ventana raíz (menú) y la variable sonido_var.
    global ventana_principal, MAIN_GEOMETRY, sonido_var
    ventana_principal = tk.Tk()
    ventana_principal.title("Menú Principal")
    ventana_principal.geometry(MAIN_GEOMETRY)
    ventana_principal.state('zoomed')

    try:
        sonido_var = tk.BooleanVar(ventana_principal, value=True)
    except Exception:
        sonido_var = tk.BooleanVar(value=True)

    frame_principal = tk.Frame(ventana_principal, bg="#e6f2ff")
    frame_principal.pack(expand=True, fill='both')

    etiqueta = tk.Label(frame_principal, text="Bienvenido", font=("Arial", 32, "bold"), bg="#e6f2ff")
    etiqueta.pack(pady=40)

    boton_jugar = tk.Button(frame_principal, text="Jugar", font=("Arial", 20), width=20, height=2, bg="#4CAF50", fg="white", command=abrir_ventana_juego)
    boton_jugar.pack(pady=20)

    boton_puntajes = tk.Button(frame_principal, text="Puntajes", font=("Arial", 20), width=20, height=2, bg="#9E9E9E", fg="white", command=abrir_ventana_puntajes)
    boton_puntajes.pack(pady=10)

    boton_config = tk.Button(frame_principal, text="Configuraciones", font=("Arial", 20), width=20, height=2, bg="#2196F3", fg="white", command=abrir_configuracion)
    boton_config.pack(pady=20)

    boton_salir = tk.Button(frame_principal, text="Salir", font=("Arial", 16), width=12, height=1, bg="#f44336", fg="white", command=ventana_principal.destroy)
    boton_salir.pack(pady=20)

def crear_ventana_configuracion(): # Crea ventana de configuraciones (sonido, skin, volumen).
    global ventana_configuracion, sonido_var
    ventana_configuracion = tk.Toplevel()
    ventana_configuracion.title("Configuraciones")
    ventana_configuracion.geometry("640x640")
    ventana_configuracion.state('zoomed')
    ventana_configuracion.withdraw()

    frame_config = tk.Frame(ventana_configuracion, bg="#fffbe6")
    frame_config.pack(expand=True, fill='both')

    etiqueta_config = tk.Label(frame_config, text="Configuraciones", font=("Arial", 28, "bold"), bg="#fffbe6")
    etiqueta_config.pack(pady=40)

    switch_musica = tk.Checkbutton(frame_config, text="Activar sonido", font=("Arial", 18), variable=sonido_var, onvalue=True, offvalue=False, bg="#fffbe6", command=toggle_music)
    switch_musica.pack(pady=20)

    boton_skin = tk.Button(frame_config, text="Skin", font=("Arial", 18), width=20, height=2, bg="#9C27B0", fg="white", command=abrir_ventana_skin)
    boton_skin.pack(pady=20)

    boton_volumen = tk.Button(frame_config, text="Ajustar el volumen de los sonidos", font=("Arial", 18), width=30, height=2, bg="#FF9800", fg="white", command=abrir_ventana_volumen)
    boton_volumen.pack(pady=20)

    boton_volver = tk.Button(frame_config, text="Volver al menú", font=("Arial", 18), width=20, height=2, bg="#f44336", fg="white", command=volver_al_menu)
    boton_volver.pack(pady=40)

# ------------------------------------------------------------------
# Inicialización / Main
# ------------------------------------------------------------------
crear_ventana_principal()
crear_ventana_configuracion()

_init_music()
try: # Inicia la música si está activada
    if sonido_var is not None and sonido_var.get(): # si está activada
        play_music_loop() # inicia la música
except Exception:
    pass

ventana_principal.mainloop()
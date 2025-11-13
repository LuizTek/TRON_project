OBJETIVO PRINCIPAL

El objetivo de este proyecto es crear una versión básica del juego Tron usando Python 
y la librería Tkinter. La idea es que el jugador controle una moto que deja una estela 
mientras se mueve, y el reto es no chocar con ninguna estela, ni la propia ni la de los 
enemigos.







ALGUNOS PROBLEMAS ENFRENTADOS

- Problema con el virtual environment: se intentó instalar el ambiente virtual y no se pudo porque
decía que el path no correspondía, al final lo que pasó fue que el venv no estaba activado, era cuestión de activarlo

-Problema para almacenar los puntos y pasarlos a un .txt y devolver los 3 mejores: No sabía
cómo implementar esta característica y el cómo manejar este txt. Se usó una función que 
compara cada valor con los mejores actuales y los va actualizando. También se separó la l
ectura (_leer_texto_completo()) del análisis (cargar_top3_desde_texto()), lo que ayuda
 a mantener el código limpio. Usando la librería os.

-Detectar si una entidad (jugador o bot) choca con cualquier estela del juego:
Se utilizó un sistema de listas enlazadas para poder resolver el tema de las posiciones, posterior
a esto se usaron funciones recursivas como nodo_coincide() para recorrer cada 
estela nodo por nodo. Luego, verifica_colision_con_todas_estelas() llama a esa 
función para cada entidad, evitando ciclos.

-Qué pasa si una entidad muere: Esto fue un reto debido a que se tiene que hacer la 
diferenciacion entre jugador y los bots. Para resolverlo se dividió la lógica 
en funciones pequeñas: guardar_puntaje(), respawn(), aumentar_velocidad(), etc. 
Así se evita que manejar_muerte() sea una función gigante y se mantuvo el orden debido a lo
fácil que es desordenarse en este tipo de proyectos.

-Es el loop principal del juego: Debido a que este se encarga de mover al jugador y los bots, 
verificar colisiones y programar el siguiente movimiento. La solución fue usar 
after() para llamar a mover_tick() de forma recursiva, creando un ciclo que está bajo control. 

-Agregar nodos a la estela de una entidad y recortarla: Debido a que eran listas enlazadas, el
proceso era distinto, no sabía bien el cómo implementarla. Usando Copilot entendí que 
una manera de resolverlo era el usar una estructura de nodos con next. Se controla la 
longitud con una constante (LONGITUD_ESTELA) y se recorta con trim_trail().







FUNCIONES

Dirección y Movimiento
- delta_para(d): Devuelve cuánto se mueve (dx, dy) según la dirección ("Up", "Down", "Left", "Right").
- direccion_aleatoria(): Elige una dirección al azar entre las cuatro posibles.
- wrap_coords(ent): Si una entidad sale del canvas, la hace aparecer por el lado opuesto.
- posible_cambio_direccion(ent): Lógica simple para que los bots cambien de dirección sin retroceder.
- cambiar_direccion(event): Cambia la dirección del jugador cuando se presionan las flechas del teclado.

Ciclo de Juego y Movimiento
- mover_jugador(): Mueve al jugador, añade su estela, revisa colisiones y aplica wrap.
- mover_bot1() / mover_bot2() / mover_bot3(): Mueven a cada bot, aplican lógica de dirección y revisan colisiones.
- aumentar_velocidad(): Hace que el juego vaya más rápido reduciendo el tiempo entre ticks.
- mover_tick(): Es el loop principal del juego, llama a las funciones de movimiento y programa el siguiente tick.
- iniciar_partida(): Reinicia todo para empezar una nueva partida.

Estelas y Colisiones
- crear_nodo_trail(x, y, tid): Crea un nodo de estela con posición y un identificador.
- anadir_trail_a(ent, x, y): Añade un nodo a la estela de una entidad y recorta si es muy larga.
- trim_trail(ent): Recorta la estela para que no supere la longitud máxima.
- limpiar_trail_ent(ent): Borra todos los nodos de la estela de una entidad.
- nodo_coincide(nodo, hx, hy): Revisa si hay un nodo en una posición específica.
- verifica_colision_con_todas_estelas(ent): Verifica si una entidad chocó con alguna estela.
- colision_con_estela_jugador(ent): Verifica si una entidad chocó con la estela del jugador.

Entidades y Estado
- crear_entidades(): Crea al jugador y los bots con sus posiciones y estelas vacías.
- respawn(ent, sx, sy): Reaparece una entidad en una posición nueva y limpia su estela.
- manejar_muerte(ent): Si muere el jugador, guarda el puntaje. Si muere un bot, lo recompensa y lo respawnea.

Música y Sonido (usando pygame)
- _init_music(): Inicializa el sistema de sonido si pygame está disponible.
- play_music_loop(): Reproduce música en bucle si el sonido está activado.
- parar_musica(): Detiene la música.
- toggle_music(): Activa o desactiva la música según el botón de configuración.
- set_music_volume(v): Cambia el volumen de la música (valor entre 0.0 y 1.0).

Puntajes
- guardar_puntaje(valor): Guarda un puntaje en el archivo scores.txt.
- _leer_texto_completo(): Lee todo el contenido del archivo de puntajes.
- cargar_top3_desde_texto(): Busca los tres mejores puntajes en el texto.
- abrir_ventana_puntajes(): Abre la ventana que muestra el top 3 de puntajes.

Interfaz Gráfica (Tkinter)
- dibujar_borde_canvas(event=None): Redibuja el borde del canvas si cambia de tamaño.
- dibujar_cabezas_vista_previa(): Dibuja las cabezas del jugador y los bots al inicio.
- actualizar_puntuacion(): Actualiza el panel lateral con los puntos actuales.
- incrementar_puntuacion(v): Suma puntos y actualiza la vista.
- actualizar_color_jugador(nuevo_color): Cambia el color del jugador y su estela.

Ventanas y Navegación
- abrir_ventana_skin(): Abre la ventana para elegir el color del jugador.
- abrir_ventana_volumen(): Abre la ventana para ajustar el volumen.
- abrir_ventana_juego(): Crea la ventana principal del juego y activa el teclado.
- crear_ventana_principal(): Crea el menú principal con los botones.
- crear_ventana_configuracion(): Crea la ventana de configuración (sonido, color, volumen).
- abrir_configuracion() / volver_al_menu(): Permiten moverse entre el menú y la configuración.







Referencias:

-Uso del Copilot en la funcion trim_trail, toggle_music, _leer_texto_completo(el entender cómo funcioina la librería os), 
wrap_coords, el uso de la librería random y el entender cómo poder implementar la lógica que tenía en mente para la función delta_para(d)
-El sonido fue sacado de (la referencia la monté el 28/10/2025): (S/f). Pixabay.com. Recuperado el 28 de octubre de 2025, de https://pixabay.com/es/sound-effects/search/8-bit/
-Para la implementación de Pygame: de Video Juegos, C. E.-D. [@codigoespinoza2]. (s/f). Cómo Instalar y Configurar Pygame en Visual Studio Code [[Object Object]]. Youtube. Recuperado el 28 de octubre de 2025, de https://www.youtube.com/watch?v=-IRMWgjOMDo



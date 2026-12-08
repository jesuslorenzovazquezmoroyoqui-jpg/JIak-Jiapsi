import asyncio
import flet as ft
import logica

datos = logica.cargar_datos("data/diccionario.json")

COLOR_FONDO = "#161412"
COLOR_SIDEBAR = "#211D1A"
COLOR_TARJETA = "#2B2622"
COLOR_ACENTO = "#D48435"
COLOR_EXITO = "#8FBC8F"

FRASES_EJEMPLO = [
    "Hola",
    "Como estas",
    "Estoy bien",
    "Muchas gracias",
    "Si",
    "No",
]


def main(page: ft.Page):
    page.title = "Jiapsi • Lengua, Historia y Cultura Yaqui"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = COLOR_FONDO
    page.padding = 0

    clipboard = ft.Clipboard()
    page.services.append(clipboard)

    # ==========================================
    # 1. VISTA: TRADUCTOR (DOBLE CAJA EN VIVO)
    # ==========================================
    estado_traductor = {"de": "espanol", "a": "yaqui"}

    etiqueta_origen = ft.Text("Español:", size=14, weight=ft.FontWeight.BOLD, color="#E6DDD5")
    etiqueta_destino = ft.Text("Hiak Noki (Yaqui):", size=14, weight=ft.FontWeight.BOLD, color="#E6DDD5")

    caja_origen = ft.TextField(
        multiline=True,
        min_lines=4,
        max_lines=5,
        hint_text="Escribe una palabra o frase...",
        bgcolor=COLOR_FONDO,
        border_color="#3A332D",
        focused_border_color=COLOR_ACENTO,
        cursor_color=COLOR_ACENTO,
        text_size=15,
    )

    caja_destino = ft.TextField(
        multiline=True,
        min_lines=4,
        max_lines=5,
        read_only=True,
        bgcolor=COLOR_FONDO,
        border_color="#3A332D",
        text_size=16,
        color=COLOR_ACENTO,
    )

    texto_estado = ft.Text(
        "Escribe una palabra o frase para traducir",
        size=13,
        color="#A89F96",
        expand=True,
    )

    def ejecutar_traduccion(e=None):
        texto = caja_origen.value or ""
        if not texto.strip():
            caja_destino.value = ""
            texto_estado.value = "Escribe una palabra o frase para traducir"
            texto_estado.color = "#A89F96"
            page.update()
            return

        resultado = logica.traducir(
            datos,
            texto,
            de=estado_traductor["de"],
            a=estado_traductor["a"],
        )

        if resultado:
            caja_destino.value = resultado
            texto_estado.value = "Coincidencia exacta"
            texto_estado.color = COLOR_EXITO
        else:
            caja_destino.value = ""
            texto_estado.value = "No encontrado en el diccionario"
            texto_estado.color = "#A89F96"

        page.update()

    caja_origen.on_change = ejecutar_traduccion

    def invertir_idiomas(e):
        if estado_traductor["de"] == "espanol":
            estado_traductor["de"] = "yaqui"
            estado_traductor["a"] = "espanol"
            etiqueta_origen.value = "Hiak Noki (Yaqui):"
            etiqueta_destino.value = "Español:"
        else:
            estado_traductor["de"] = "espanol"
            estado_traductor["a"] = "yaqui"
            etiqueta_origen.value = "Español:"
            etiqueta_destino.value = "Hiak Noki (Yaqui):"

        if caja_destino.value:
            caja_origen.value = caja_destino.value
        ejecutar_traduccion()

    async def copiar_traduccion(e):
        if not caja_destino.value:
            return
        await clipboard.set(caja_destino.value)
        boton_copiar_resultado.icon = ft.Icons.CHECK
        boton_copiar_resultado.icon_color = COLOR_EXITO
        texto_estado.value = "Resultado copiado al portapapeles"
        texto_estado.color = COLOR_EXITO
        page.update()
        await asyncio.sleep(1.5)
        boton_copiar_resultado.icon = ft.Icons.CONTENT_COPY
        boton_copiar_resultado.icon_color = "#E6DDD5"
        texto_estado.value = "Coincidencia exacta"
        texto_estado.color = COLOR_EXITO
        page.update()

    boton_copiar_resultado = ft.Button(
        "Copiar resultado",
        icon=ft.Icons.CONTENT_COPY,
        bgcolor="#1F1C19",
        color="#E6DDD5",
        on_click=copiar_traduccion,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=8),
            padding=12,
        ),
    )

    def crear_boton_ejemplo(frase):
        def al_elegir_ejemplo(e):
            if estado_traductor["de"] != "espanol":
                invertir_idiomas(None)
            caja_origen.value = frase
            ejecutar_traduccion()

        return ft.Button(
            frase,
            bgcolor=COLOR_FONDO,
            color="#E6DDD5",
            on_click=al_elegir_ejemplo,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=12,
            ),
        )

    vista_traductor = ft.Container(
        bgcolor=COLOR_TARJETA,
        border_radius=16,
        padding=28,
        expand=True,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=14,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Text(
                    "Traductor Español ↔ Hiak Noki",
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color="#FFFFFF",
                ),
                ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Container(content=etiqueta_origen, expand=True),
                        ft.Button(
                            "Invertir idiomas",
                            icon=ft.Icons.SWAP_HORIZ,
                            bgcolor=COLOR_ACENTO,
                            color="#FFFFFF",
                            on_click=invertir_idiomas,
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=8),
                                padding=12,
                            ),
                        ),
                    ],
                ),
                caja_origen,
                etiqueta_destino,
                caja_destino,
                ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[texto_estado, boton_copiar_resultado],
                ),
                ft.Container(height=6),
                ft.Text("Frases rápidas de ejemplo:", size=13, weight=ft.FontWeight.BOLD, color="#E6DDD5"),
                ft.Row(
                    scroll=ft.ScrollMode.AUTO,
                    spacing=10,
                    controls=[crear_boton_ejemplo(frase) for frase in FRASES_EJEMPLO],
                ),
            ],
        ),
    )

    # ==========================================
    # 2. VISTA: GLOSARIO COMPLETO
    # ==========================================
    campo_glosario = ft.TextField(
        label="Buscar en el glosario",
        expand=True,
        bgcolor=COLOR_TARJETA,
        border_color="#3A332D",
        focused_border_color=COLOR_ACENTO,
        cursor_color=COLOR_ACENTO,
    )

    contenedor_resultados = ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=10,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    def crear_tarjeta(entrada):
        async def copiar_frase(e):
            await clipboard.set(entrada["yaqui"])
            boton_copiar.icon = ft.Icons.CHECK
            boton_copiar.icon_color = COLOR_ACENTO
            page.update()
            await asyncio.sleep(1.5)
            boton_copiar.icon = ft.Icons.CONTENT_COPY
            boton_copiar.icon_color = "#A89F96"
            page.update()

        boton_copiar = ft.IconButton(
            icon=ft.Icons.CONTENT_COPY,
            icon_size=18,
            icon_color="#A89F96",
            tooltip="Copiar frase en Hiak Noki",
            on_click=copiar_frase,
        )

        etiqueta_categoria = ft.Container(
            content=ft.Text(entrada.get("categoria", "Sin categoría"), size=11, color="#B8AFA6"),
            padding=ft.Padding(left=10, top=4, right=10, bottom=4),
            border_radius=12,
            bgcolor="#1F1C19",
            border=ft.Border.all(1, "#3D3630"),
        )

        return ft.Card(
            margin=0,
            bgcolor=COLOR_TARJETA,
            content=ft.Container(
                padding=16,
                content=ft.Column(
                    spacing=8,
                    controls=[
                        ft.Row(
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Text(
                                    entrada["yaqui"],
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                    color=COLOR_ACENTO,
                                    expand=True,
                                ),
                                etiqueta_categoria,
                                boton_copiar,
                            ],
                        ),
                        ft.Text(entrada["espanol"], size=15, color="#F2ECE6"),
                    ],
                ),
            ),
        )

    def crear_tarjeta_aviso(titulo, detalle):
        return ft.Card(
            margin=0,
            bgcolor=COLOR_TARJETA,
            content=ft.Container(
                padding=16,
                content=ft.Column(
                    spacing=6,
                    controls=[
                        ft.Text(titulo, size=16, weight=ft.FontWeight.BOLD, color=COLOR_ACENTO),
                        ft.Text(detalle, size=14, opacity=0.8),
                    ],
                ),
            ),
        )

    for entrada in datos:
        contenedor_resultados.controls.append(crear_tarjeta(entrada))

    def buscar_glosario(e):
        contenedor_resultados.controls.clear()
        if not (campo_glosario.value or "").strip():
            for item in datos:
                contenedor_resultados.controls.append(crear_tarjeta(item))
            page.update()
            return

        respuesta = logica.buscar_palabra(datos, campo_glosario.value)

        if respuesta["encontrado"]:
            for resultado in respuesta["resultados"]:
                contenedor_resultados.controls.append(crear_tarjeta(resultado))
        elif respuesta["sugerencias"]:
            sugerencias = ", ".join(respuesta["sugerencias"])
            contenedor_resultados.controls.append(
                crear_tarjeta_aviso("No se encontraron resultados exactos", f"¿Quisiste decir: {sugerencias}?")
            )
        else:
            contenedor_resultados.controls.append(
                crear_tarjeta_aviso("No se encontraron resultados ni sugerencias", "Intenta con otra palabra o frase.")
            )
        page.update()

    campo_glosario.on_submit = buscar_glosario

    def elegir_categoria(e):
        contenedor_resultados.controls.clear()
        palabras = logica.filtrar_por_categoria(datos, menu_categorias.value)
        for palabra in palabras:
            contenedor_resultados.controls.append(crear_tarjeta(palabra))
        page.update()

    opciones_categorias = [ft.DropdownOption("Todas")] + [
        ft.DropdownOption(categoria) for categoria in logica.listar_categorias(datos)
    ]

    menu_categorias = ft.Dropdown(
        label="Filtrar por categoría",
        expand=True,
        bgcolor=COLOR_TARJETA,
        border_color="#3A332D",
        focused_border_color=COLOR_ACENTO,
        options=opciones_categorias,
        on_select=elegir_categoria,
    )

    vista_glosario = ft.Column(
        width=620,
        expand=True,
        spacing=12,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            ft.Text("Glosario Completo", size=24, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
            ft.Row(
                spacing=10,
                controls=[
                    campo_glosario,
                    ft.Button("Buscar", bgcolor=COLOR_ACENTO, color=COLOR_FONDO, on_click=buscar_glosario),
                ],
            ),
            ft.Row([menu_categorias]),
            contenedor_resultados,
        ],
    )

    # ==========================================
    # 3. BARRA LATERAL Y NAVEGACIÓN
    # ==========================================
    botones_menu = []

    def marcar_activo(boton_seleccionado):
        for b in botones_menu:
            b.bgcolor = COLOR_ACENTO if b is boton_seleccionado else COLOR_SIDEBAR
            b.color = "#FFFFFF" if b is boton_seleccionado else "#E6DDD5"
        page.update()

    def crear_boton_menu(texto, icon, on_click, activo=False):
        def al_clic(e):
            marcar_activo(boton)
            on_click(e)

        boton = ft.Button(
            texto,
            icon=icon,
            on_click=al_clic,
            bgcolor=COLOR_ACENTO if activo else COLOR_SIDEBAR,
            color="#FFFFFF" if activo else "#E6DDD5",
            style=ft.ButtonStyle(
                alignment=ft.Alignment(-1, 0),
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=12,
            ),
        )
        botones_menu.append(boton)
        return boton

    barra_lateral = ft.Container(
        width=240,
        bgcolor=COLOR_SIDEBAR,
        padding=20,
        content=ft.Column(
            spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Column(
                    spacing=2,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text("J I A P S I", size=24, weight=ft.FontWeight.BOLD, color=COLOR_ACENTO),
                        ft.Text("Nación Yaqui • Sonora", size=12, color="#A89F96"),
                    ],
                ),
                ft.Container(height=12),
                crear_boton_menu("Traductor", ft.Icons.TRANSLATE, lambda e: cambiar_vista(vista_traductor), activo=True),
                crear_boton_menu("Glosario Completo", ft.Icons.MENU_BOOK, lambda e: cambiar_vista(vista_glosario)),
                crear_boton_menu("Historia Yaqui", ft.Icons.HISTORY_EDU, lambda e: None),
                crear_boton_menu("Los 8 Pueblos", ft.Icons.LOCATION_ON, lambda e: None),
                crear_boton_menu("Tradiciones", ft.Icons.THEATER_COMEDY, lambda e: None),
                crear_boton_menu("Trivia Yaqui", ft.Icons.QUIZ, lambda e: None),
                ft.Container(expand=True),
                ft.Text(
                    f"{len(datos)} palabras y frases",
                    size=12,
                    color="#A89F96",
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
        ),
    )

    area_contenido = ft.Container(
        expand=True,
        padding=24,
        alignment=ft.Alignment(0, -1),
        content=vista_traductor,
    )

    def cambiar_vista(vista):
        area_contenido.content = vista
        page.update()

    layout_principal = ft.Row(
        expand=True,
        spacing=0,
        controls=[barra_lateral, area_contenido],
    )

    page.add(layout_principal)


ft.run(main)
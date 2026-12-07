import flet as ft
import logica
datos = logica.cargar_datos("diccionario.json")

def main(page: ft.Page):
    page.title = "Jiapsi - Traductor Yaqui"
    page.padding = 20
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    campo = ft.TextField(label="Ingrese una palabra o frase")
    
    contenedor_resultados = ft.Column(
    scroll=ft.ScrollMode.AUTO,
    expand=True,
    spacing=10,
)
    def crear_tarjeta(entrada):
        return ft.Card(
            margin=0,
            content=ft.Container(
                padding=16,
                content=ft.Column(
                    spacing=6,
                    controls=ft.Column(
                        spacing=6,
                        controls=[
                            ft.Text(entrada["yaqui"], size=18, weight=ft.FontWeight.BOLD),
                            ft.Text(entrada["espanol"], size=15, opacity=0.85),
                            ft.Text(entrada.get("categoria", "Sin categoría"), size=12, italic=True, opacity=0.6),
                        ],
                    ),
                )
            )      
        )

    def crear_tarjeta_aviso(titulo, detalle):
        return ft.Card(
            margin=0,
            content=ft.Container(
                padding=16,
                content=ft.Column(
                    spacing=6,
                        controls=[
                            ft.Text(titulo, size=16, weight=ft.FontWeight.BOLD),
                            ft.Text(detalle, size=14, opacity=0.8),
                        ],
                    ),
                )
            )      
        
    
    def buscar(e):
        contenedor_resultados.controls.clear()
        respuesta = logica.buscar_palabra(datos, campo.value)

        if respuesta["encontrado"]:
            for resultado in respuesta["resultados"]:
                contenedor_resultados.controls.append(crear_tarjeta(resultado))
        elif respuesta["sugerencias"]:  
            sugerencias = ",".join(respuesta["sugerencias"])
            contenedor_resultados.controls.append(
                crear_tarjeta_aviso("No se encontraron resultados exactos", f"Quisiste decir: {sugerencias}?"))
        else:
            contenedor_resultados.controls.append(
                crear_tarjeta_aviso("No se encontraron resultados ni sugerencias", "Intenta con otra palabra o frase."""))

        page.update()

    def elegir(e):
        contenedor_resultados.controls.clear()
        palabras = logica.filtrar_por_categoria(datos, menu_categorias.value)
        for palabra in palabras:
            contenedor_resultados.controls.append(crear_tarjeta(palabra))
        page.update()

    menu_categorias = ft.Dropdown(
        label="Filtrar por categoría",
        width=520,
        options=[ft.DropdownOption(categoria) for categoria in logica.listar_categorias(datos)],
        on_select=elegir
    )

    columna_principal = ft.Column(
        width=520,
        expand=True,
        spacing=12,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            campo,
            ft.Row([ft.Button("Buscar", on_click=buscar)], alignment=ft.MainAxisAlignment.CENTER),
            menu_categorias,
            contenedor_resultados,

        ],
    )

    page.add(columna_principal)

ft.run(main)


import flet as ft

from unified_ui import App, tools



def ui(app):
    app.add_element(ft.Container(
        width=tools.adapt_width(app, 100),
        height=tools.adapt_height(app, 100),
        bgcolor=app.theme.button,
        border_radius=app.theme.border_radius,
        alignment=ft.Alignment(0, 0),
        content=tools.primary_text(app, "100 x 100", font_size=32),
    ))



app = App()
app.set_size("1/2")
app.set_version("1.0.0")
app.set_ui(ui)
app.run("Full Element")

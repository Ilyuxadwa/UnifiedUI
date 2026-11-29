import flet as ft

from unified_ui import App, tools



def ui(app):
    app.add_element(ft.Container(
        width=tools.adapt_dimensions(app, "w", 100),
        height=tools.adapt_dimensions(app, "h", 100),
        bgcolor=app.theme.button,
        border_radius=app.theme.border_radius,
        alignment=ft.Alignment(0, 0),
        content=ft.Text("100 x 100", style=tools.primary_text_style(app, 32)),
    ))



app = App()
app.set_size("1/2")
app.set_version("1.0.0")
app.set_ui(ui)
app.run("Full Element")

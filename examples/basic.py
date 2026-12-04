import sys
import os
import flet as ft
 
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "unified_ui", "scripts")))
 
from unified_ui import App, Settings, tools
from unified_ui.logger import Logger


 
settings = Settings()
example_settings_category = settings.add_category("example", "Example Settings")
example_settings_category.add_dropdown("dropdown", "Example Dropdown", "option1", ["option1", "option2", "option3"],
                        on_change=lambda value: print(f"Dropdown changed to: {value}"))
example_settings_category.add_toggle("toggle", "Example Toggle", True, on_change=lambda value: print(f"Toggle changed to: {value}"))
example_settings_category.add_text("text", "Example Text", "Hello, World!", on_change=lambda value
                    : print(f"Text changed to: {value}"))
example_settings_category.add_slider("slider", "Example Slider", 0.5, min_value=0.0, max_value=1.0, on_change=lambda value: print(f"Slider changed to: {value}"))
example_settings_category.add_directory("directory", "Example Directory", on_change=lambda value: print(f"Directory changed to: {value}"))



def ui(app):

    logger = Logger()
    table = tools.Table(app, 12).cols("Column 1", "Column 2", "Column 3").add_row("Some 1", "Information 1", "Here 1").add_row("Some 2", "Information 2", "Here 2")
    table.size(w=80, h=50)

    for i in range(4):
        logger.info("This is test log.")
        logger.warn("Testing the warn system.")
        logger.error("Testing the error.")
        logger.success("You did it!")
        logger.fail("Oh no, again fail...")
        
    date_picker = ft.DatePicker()
    app.add_element(app.alignment("rcenter",
                        tools.main_button(app, "Main Button", w=14, h=10, font_size=18, icon=ft.Icons.SETTINGS_ROUNDED, on_click=lambda: app.page.show_dialog(date_picker)),
                        tools.additional_button(app, "Additional Button", w=16, h=8, font_size=18, icon=ft.Icons.SETTINGS_ROUNDED, on_click=lambda: app.show_logs(logger)),
                        tools.ok_button(app, "Okay", w=12, h=6, font_size=18),
                        tools.cancel_button(app, "Cancel", w=12, h=6, font_size=18),
                    expand=True))
    app.add_element(app.alignment("rspace_around",
                        tools.primary_text(app, "Primary Text", font_size=32),
                        tools.secondary_text(app, "Secondary Text", font_size=32),
                    expand=True))
    app.add_element(app.alignment("rspace_evenly",
                        tools.entry(app, "Entry 1", w=32, h=16, font_size=18, hint_text="Text"),
                        tools.dropdown(app, ["Option 1", "Option 2", "Option 3"], label="Dropdown 1", w=16, h=16, font_size=18),
                        tools.slider(app, w=20, h=6),
                    expand=True))
    app.add_element(app.alignment("rspace_evenly",
                        tools.radio_group(app, tools.radio(app, "Radio 1", "option1", w=10, font_size=18), tools.radio(app, "Radio 2", "option2", w=10, font_size=18)),
                        tools.checkbox(app, "Checkbox", w=10, font_size=18),
                        tools.switch(app, "Switch", w=12, font_size=18),
                    expand=True))
    app.add_element(app.alignment("rspace_evenly",
                        tools.progress_bar(app, w=32, h=4, value=0.7),
                        tools.progress_ring(app, size=8, value=0.4),
                    expand=True))
    app.add_element(app.alignment("rcenter",
                        table.build(),
                    expand=True, h=50))

    
def main(app):
    print("The continuation of the app is running...")



app = App()
app.set_orientation("landscape")
app.set_size("1/2")
app.custom_settings(settings)
app.set_version("1.0.0")
app.set_ui(ui)
app.set_next(main)
app.allow_delete_saved()
app.run("My App")
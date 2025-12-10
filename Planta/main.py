import flet as ft
import src.services.database as database
from src.views.view import View
from src.controllers.controller import Controller

def main(page: ft.Page):
    """
    The main entry point for the Flet application.
    """
    page.title = "Gestor de Producción"
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.window_width = 1200
    page.window_height = 800

    # Inicializar la base de datos
    database.init_db()
    
    # Crear las instancias de la Vista y el Controlador
    view = View(page)
    controller = Controller(page, view)
    
    # Configurar los manejadores de eventos
    controller.setup_event_handlers()
    
    # Cargar los datos iniciales del dashboard
    controller.initial_load()
    
    # Actualizar la página para mostrar la UI
    page.update()

if __name__ == '__main__':
    ft.app(target=main)

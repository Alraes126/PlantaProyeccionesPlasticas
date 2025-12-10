import flet as ft
import random
import datetime

class View:
    def __init__(self, page: ft.Page):
        self.page = page
        
        # --- Selectores de Fecha/Hora ---
        self.date_picker = ft.DatePicker(
            first_date=datetime.datetime(2023, 1, 1),
            last_date=datetime.datetime(2030, 12, 31),
        )
        self.time_picker = ft.TimePicker()

        # --- Formulario de Ingreso ---
        self.producto = ft.Dropdown(label="Producto")
        self.lote = ft.TextField(label="Lote")
        self.maquina = ft.Dropdown(label="Máquina", options=[ft.dropdown.Option(str(i)) for i in range(1, 21)])
        self.operario = ft.Dropdown(label="Operario")
        
        self.fecha = ft.TextField(label="Fecha", read_only=True)
        self.fecha_button = ft.IconButton(icon=ft.Icons.CALENDAR_MONTH, tooltip="Seleccionar Fecha")
        
        self.hora_inicio_turno = ft.TextField(label="Hora Inicio Turno", read_only=True)
        self.hora_inicio_turno_button = ft.IconButton(icon=ft.Icons.ACCESS_TIME, tooltip="Seleccionar Hora")
        
        self.hora_final_turno = ft.TextField(label="Hora Final Turno", read_only=True)
        self.hora_final_turno_button = ft.IconButton(icon=ft.Icons.ACCESS_TIME, tooltip="Seleccionar Hora")

        self.inicio_cont = ft.TextField(label="Inicio Contador", keyboard_type=ft.KeyboardType.NUMBER, value="0")
        self.final_cont = ft.TextField(label="Final Contador", keyboard_type=ft.KeyboardType.NUMBER, value="0")
        self.und_buenas = ft.TextField(label="Unidades Buenas", keyboard_type=ft.KeyboardType.NUMBER, value="0")
        self.und_malas = ft.TextField(label="Unidades Malas", keyboard_type=ft.KeyboardType.NUMBER, value="0")
        self.color = ft.TextField(label="Color")
        self.saldo_por = ft.TextField(label="Saldo Por")
        self.no_cajas = ft.TextField(label="No. de Cajas", keyboard_type=ft.KeyboardType.NUMBER, value="0")
        self.observaciones = ft.TextField(label="Observaciones", multiline=True)
        self.paros_container = ft.Column(scroll=ft.ScrollMode.ADAPTIVE, height=150)
        
        self.add_paro_button = ft.IconButton(icon=ft.Icons.ADD, tooltip="Agregar Paro")
        self.save_button = ft.ElevatedButton(text="Guardar", icon=ft.Icons.SAVE)
        self.clear_button = ft.ElevatedButton(text="Limpiar", icon=ft.Icons.CLEAR)
        
        # --- Pestaña de Productos ---
        self.new_product_name = ft.TextField(label="Nombre del nuevo producto", expand=True)
        self.add_product_button = ft.ElevatedButton(text="Añadir Producto", icon=ft.Icons.ADD)
        self.products_list = ft.ListView(expand=True, spacing=10)

        # --- Pestaña de Historial ---
        self.history_list = ft.ListView(expand=True, spacing=10)


        # --- Pestaña de Operarios ---
        self.operator_name = ft.TextField(label="Nombre", expand=True)
        self.operator_surnames = ft.TextField(label="Apellidos", expand=True)
        self.operator_id_card = ft.TextField(label="Cédula", expand=True)
        self.operator_shift = ft.TextField(label="Turno", expand=True)
        self.add_operator_button = ft.ElevatedButton(text="Añadir Operario", icon=ft.Icons.ADD)
        self.operators_list = ft.ListView(expand=True, spacing=10)

        self.tabs = ft.Tabs(selected_index=0, animation_duration=300, expand=1)
        self.setup_layout()

    def setup_layout(self):
        self.page.overlay.extend([self.date_picker, self.time_picker])

        form_layout = ft.Column(controls=[
            ft.Row([self.producto, self.lote, self.maquina]),
            ft.Row([self.operario, self.fecha, self.fecha_button]),
            ft.Row([self.hora_inicio_turno, self.hora_inicio_turno_button, self.hora_final_turno, self.hora_final_turno_button]),
            ft.Divider(),
            ft.Row([self.inicio_cont, self.final_cont]),
            ft.Row([self.und_buenas, self.und_malas]),
            ft.Row([self.color, self.saldo_por, self.no_cajas]),
            self.observaciones,
            ft.Divider(),
            ft.Row([ft.Text("Tiempos de Paro", style=ft.TextThemeStyle.HEADLINE_SMALL), self.add_paro_button]),
            self.paros_container,
            ft.Divider(),
            ft.Row([self.save_button, self.clear_button])
        ], scroll=ft.ScrollMode.ADAPTIVE)

        products_layout = ft.Column([
            ft.Row([ft.Text("Gestion de Productos", style=ft.TextThemeStyle.HEADLINE_MEDIUM)]),
            ft.Row([self.new_product_name, self.add_product_button]),
            ft.Text("Productos Existentes:"),
            self.products_list
        ], expand=True)

        history_layout = ft.Column([
            ft.Text("Historial de Reportes", style=ft.TextThemeStyle.HEADLINE_MEDIUM),
            self.history_list
        ], expand=True)

        operators_layout = ft.Column([
            ft.Row([ft.Text("Gestion de Operarios", style=ft.TextThemeStyle.HEADLINE_MEDIUM)]),
            ft.Row([self.operator_name, self.operator_surnames]),
            ft.Row([self.operator_id_card, self.operator_shift]),
            ft.Row([self.add_operator_button]),
            ft.Text("Operarios Registrados:"),
            self.operators_list
        ], expand=True)

        self.tabs.tabs = [
            ft.Tab(text="Ingreso", icon=ft.Icons.INPUT, content=ft.Container(content=form_layout, padding=20)),
            ft.Tab(text="Productos", icon=ft.Icons.LIST, content=ft.Container(content=products_layout, padding=20)),
            ft.Tab(text="Historial", icon=ft.Icons.HISTORY, content=ft.Container(content=history_layout, padding=20)),
            ft.Tab(text="Operarios", icon=ft.Icons.PERSON, content=ft.Container(content=operators_layout, padding=20)),
        ]
        
        self.page.add(self.tabs)

    def show_snackbar(self, message: str, color: str):
        self.page.snack_bar = ft.SnackBar(content=ft.Text(message), bgcolor=color)
        self.page.snack_bar.open = True
        self.page.update()
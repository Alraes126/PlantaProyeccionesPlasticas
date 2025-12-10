import flet as ft
from src.services import database
from src.models.models import Produccion, Paro, Product, Operator
from src.views.view import View
import random
import sqlite3
import datetime

class Controller:
    BAR_CHART_COLORS = [
        ft.Colors.RED, ft.Colors.GREEN, ft.Colors.BLUE, ft.Colors.ORANGE,
        ft.Colors.PURPLE, ft.Colors.YELLOW, ft.Colors.CYAN, ft.Colors.PINK,
        ft.Colors.TEAL, ft.Colors.INDIGO, ft.Colors.LIME, ft.Colors.BROWN
    ]

    def __init__(self, page: ft.Page, view: View):
        self.page = page
        self.view = view
        self.active_time_field = None

    def setup_event_handlers(self):
        # Pickers
        self.view.date_picker.on_change = self.handle_date_change
        self.view.time_picker.on_change = self.handle_time_change
        
        # Ingreso Tab
        self.view.fecha_button.on_click = self.open_date_picker
        self.view.hora_inicio_turno_button.on_click = lambda e: self.open_time_picker(e, self.view.hora_inicio_turno)
        self.view.hora_final_turno_button.on_click = lambda e: self.open_time_picker(e, self.view.hora_final_turno)
        self.view.save_button.on_click = self.save_report
        self.view.clear_button.on_click = self.clear_form
        self.view.add_paro_button.on_click = self.add_paro_row
        
        # Productos Tab
        self.view.add_product_button.on_click = self.add_product
        
        # Operarios Tab
        self.view.add_operator_button.on_click = self.add_operator
        
        # General
        self.view.tabs.on_change = self.on_tab_change

    # --- Picker Logic ---
    def open_date_picker(self, e):
        self.page.open(self.view.date_picker)
        
    def open_time_picker(self, e, target_field: ft.TextField):
        self.active_time_field = target_field
        self.page.open(self.view.time_picker)

    def handle_date_change(self, e):
        if e.control.value:
            self.view.fecha.value = e.control.value.strftime("%d/%m/%Y")
        self.page.close(self.view.date_picker)
        self.page.update()

    def handle_time_change(self, e):
        if self.active_time_field and e.control.value:
            self.active_time_field.value = e.control.value.strftime("%H:%M")
        self.page.close(self.view.time_picker)
        self.page.update()

    # --- Product Logic ---
    def add_product(self, e):
        name = self.view.new_product_name.value
        if not name:
            self.view.show_snackbar("El nombre del producto no puede estar vacío.", ft.Colors.YELLOW_200)
            return
        try:
            database.insert_product(name)
            self.view.show_snackbar(f"Producto '{name}' añadido.", ft.Colors.GREEN_200)
            self.view.new_product_name.value = ""
            self.update_product_lists()
        except sqlite3.IntegrityError:
            self.view.show_snackbar(f"El producto '{name}' ya existe.", ft.Colors.RED_200)
        self.page.update()

    def update_product_lists(self):
        products = database.get_all_products()
        self.view.producto.options.clear()
        for p in products:
            self.view.producto.options.append(ft.dropdown.Option(p.name))
        self.view.products_list.controls.clear()
        for p in products:
            self.view.products_list.controls.append(ft.Text(p.name))
        self.page.update()
        
    # --- Operator Logic ---
    def add_operator(self, e):
        name = self.view.operator_name.value
        surnames = self.view.operator_surnames.value
        id_card = self.view.operator_id_card.value
        shift = self.view.operator_shift.value

        if not all([name, surnames, id_card]):
            self.view.show_snackbar("Nombre, Apellidos y Cédula del operario son obligatorios.", ft.Colors.YELLOW_200)
            return
        
        try:
            new_operator = Operator(name=name, surnames=surnames, id_card=id_card, shift=shift)
            operator_id = database.insert_operator(new_operator)
            self.view.show_snackbar(f"Operario '{name} {surnames}' añadido (ID: {operator_id}).", ft.Colors.GREEN_200)
            
            # Clear fields
            self.view.operator_name.value = ""
            self.view.operator_surnames.value = ""
            self.view.operator_id_card.value = ""
            self.view.operator_shift.value = ""
            
            self.update_operator_list()
            self.update_operario_dropdown() # Update the dropdown on the Ingreso tab
        except sqlite3.IntegrityError:
            self.view.show_snackbar(f"Ya existe un operario con la cédula '{id_card}'.", ft.Colors.RED_200)
        except Exception as ex:
            self.view.show_snackbar(f"Error al añadir operario: {ex}", ft.Colors.RED_200)
        self.page.update()

    def update_operator_list(self, e=None):
        operators = database.get_all_operators()
        self.view.operators_list.controls.clear()
        if not operators:
            self.view.operators_list.controls.append(ft.Text("No hay operarios registrados."))
        else:
            for op in operators:
                self.view.operators_list.controls.append(
                    ft.Card(
                        content=ft.Container(
                            padding=10,
                            content=ft.Column([
                                ft.Text(f"ID: {op.id} | Nombre: {op.name} {op.surnames}", style=ft.TextThemeStyle.TITLE_MEDIUM),
                                ft.Text(f"Cédula: {op.id_card} | Turno: {op.shift or 'N/A'}"),
                            ])
                        )
                    )
                )
        self.page.update()

    def update_operario_dropdown(self):
        operators = database.get_all_operators()
        self.view.operario.options.clear()
        if not operators:
            self.view.operario.options.append(ft.dropdown.Option("No hay operarios"))
        else:
            for op in operators:
                self.view.operario.options.append(ft.dropdown.Option(f"{op.name} {op.surnames}"))
        self.view.operario.value = self.view.operario.options[0].key if self.view.operario.options else None
        self.page.update()

    # --- Helper Functions for Time Calculation ---
    def _parse_time(self, time_str: str) -> datetime.time | None:
        try:
            return datetime.datetime.strptime(time_str, "%H:%M").time()
        except (ValueError, TypeError):
            return None

    def _calculate_duration_str(self, start_time_str: str, end_time_str: str) -> str:
        start_time = self._parse_time(start_time_str)
        end_time = self._parse_time(end_time_str)

        if start_time and end_time:
            today = datetime.date.today()
            dt_start = datetime.datetime.combine(today, start_time)
            dt_end = datetime.datetime.combine(today, end_time)

            if dt_end < dt_start:
                dt_end += datetime.timedelta(days=1)

            duration = dt_end - dt_start
            total_minutes = int(duration.total_seconds() / 60)
            hours = total_minutes // 60
            minutes = total_minutes % 60
            return f"{hours}h {minutes}m"
        return "N/A"

    # --- History Logic ---
    def update_history_list(self, e=None):
        reports = database.get_full_production_reports()
        self.view.history_list.controls.clear()
        if not reports:
            self.view.history_list.controls.append(ft.Text("No hay reportes en el historial."))
        else:
            for report in reports:
                production_duration_str = self._calculate_duration_str(report.hora_inicio_turno, report.hora_final_turno)
                
                paros_details = []
                if report.paros:
                    for paro in report.paros:
                        paro_duration_str = self._calculate_duration_str(paro.hora_inicio, paro.hora_final)
                        paros_details.append(ft.Text(f"- De {paro.hora_inicio} a {paro.hora_final}, Cód: {paro.cod_paro} ({paro_duration_str})"))
                else:
                    paros_details.append(ft.Text("- Sin paros registrados"))

                card = ft.Card(
                    content=ft.Container(
                        padding=10,
                        content=ft.Column([
                            ft.Text(f"Reporte #{report.id} - {report.fecha}", style=ft.TextThemeStyle.TITLE_LARGE),
                            ft.Text(f"Producto: {report.producto} | Lote: {report.lote}"),
                            ft.Text(f"Operario: {report.operario} | Máquina: {report.maquina}"),
                            ft.Text(f"Duración Producción: {production_duration_str}"),
                            ft.Divider(),
                            ft.Text(f"Totales: {report.total_und} | Buenas: {report.und_buenas} | Malas: {report.und_malas}"),
                            ft.Text("Tiempos de Paro:"),
                            ft.Column(paros_details)
                        ])
                    )
                )
                self.view.history_list.controls.append(card)
        self.page.update()

    # --- Report Logic ---
    def save_report(self, e):
        try:
            if not all([self.view.producto.value, self.view.maquina.value, self.view.fecha.value, self.view.operario.value]): # operario added to validation
                self.view.show_snackbar("Producto, Máquina, Fecha y Operario son campos obligatorios.", ft.Colors.YELLOW_200)
                return

            inicio_cont_val = int(self.view.inicio_cont.value)
            final_cont_val = int(self.view.final_cont.value)
            
            new_produccion = Produccion(
                producto=self.view.producto.value, lote=self.view.lote.value, maquina=self.view.maquina.value,
                operario=self.view.operario.value, fecha=self.view.fecha.value, hora_inicio_turno=self.view.hora_inicio_turno.value,
                hora_final_turno=self.view.hora_final_turno.value, inicio_cont=inicio_cont_val,
                final_cont=final_cont_val, total_und=(final_cont_val - inicio_cont_val),
                und_buenas=int(self.view.und_buenas.value), und_malas=int(self.view.und_malas.value), color=self.view.color.value,
                saldo_por=self.view.saldo_por.value, no_cajas=int(self.view.no_cajas.value),
                observaciones=self.view.observaciones.value,
            )
            produccion_id = database.insert_produccion(new_produccion)
            
            for paro_row in self.view.paros_container.controls:
                h_inicio_field = paro_row.controls[0]
                h_final_field = paro_row.controls[2]
                cod_paro_field = paro_row.controls[4]
                if h_inicio_field.value or h_final_field.value or cod_paro_field.value:
                    database.insert_paro(Paro(produccion_id=produccion_id, hora_inicio=h_inicio_field.value, hora_final=h_final_field.value, cod_paro=cod_paro_field.value))

            self.view.show_snackbar(f"Reporte #{produccion_id} guardado.", ft.Colors.GREEN_200)
            self.clear_form()
            self.update_history_list()
            self.update_operator_list()
            self.update_operario_dropdown() # Update the dropdown on the Ingreso tab
        except ValueError:
            self.view.show_snackbar("Error: Campos numéricos inválidos.", ft.Colors.RED_200)
        except Exception as ex:
            self.view.show_snackbar(f"Error: {ex}", ft.Colors.RED_200)

    def clear_form(self, e=None):
        for field in [self.view.lote, self.view.operario, self.view.fecha, self.view.hora_inicio_turno, self.view.hora_final_turno, self.view.color, self.view.saldo_por, self.view.observaciones]:
            field.value = ""
        self.view.producto.value = None
        self.view.maquina.value = None
        self.view.operario.value = None # Clear selected operator
        for field in [self.view.inicio_cont, self.view.final_cont, self.view.und_buenas, self.view.und_malas, self.view.no_cajas]:
            field.value = "0"
        self.view.paros_container.controls.clear()
        self.page.update()

    def add_paro_row(self, e):
        h_inicio_field = ft.TextField(label="H. Inicio Paro", read_only=True, width=120)
        h_final_field = ft.TextField(label="H. Final Paro", read_only=True, width=120)
        cod_paro_field = ft.TextField(label="Cod. Paro", expand=True)

        new_row = ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        new_row.controls = [
            h_inicio_field,
            ft.IconButton(icon=ft.Icons.ACCESS_TIME, on_click=lambda _, tf=h_inicio_field: self.open_time_picker(_, tf), tooltip="Seleccionar Hora"),
            h_final_field,
            ft.IconButton(icon=ft.Icons.ACCESS_TIME, on_click=lambda _, tf=h_final_field: self.open_time_picker(_, tf), tooltip="Seleccionar Hora"),
            cod_paro_field,
            ft.IconButton(icon=ft.Icons.DELETE, on_click=self.delete_paro_row, data=new_row, tooltip="Eliminar Paro")
        ]
        self.view.paros_container.controls.append(new_row)
        self.page.update()
        
    def delete_paro_row(self, e):
        self.view.paros_container.controls.remove(e.control.data)
        self.page.update()

    # --- Tab Handling ---
    def on_tab_change(self, e):
        selected_tab_index = e.control.selected_index
        if selected_tab_index == 1: # Productos
            self.update_product_lists()
        elif selected_tab_index == 2: # Historial
            self.update_history_list()
        elif selected_tab_index == 3: # Operarios
            self.update_operator_list()
            self.update_operario_dropdown() # Ensure dropdown is updated when entering operarios tab

    def initial_load(self):
        self.update_product_lists()
        self.update_history_list()
        self.update_operator_list()
        self.update_operario_dropdown() # Initial load of operarios dropdown

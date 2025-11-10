import csv
import json
import os
from datetime import datetime
from typing import List, Any
from dataclasses import dataclass, asdict

from rich import box
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm, IntPrompt
from rich.align import Align
from rich.text import Text
from rich.rule import Rule

# MODELOS DE DATOS

@dataclass
class Pelicula:
    id_pelicula: int
    titulo: str
    genero: str
    duracion_min: int


@dataclass
class Funcion:
    id_funcion: int
    id_pelicula: int
    sala: str
    horario: str
    asientos_disponibles: int
    asientos: List[List[str]]  # Matriz de asientos


@dataclass
class Reserva:
    id_reserva: int
    nombre_cliente: str
    id_funcion: int
    cantidad_boletos: int
    asientos: List[str]  # Lista de asientos seleccionados
    fecha_reserva: str


# GESTIÓN DE PERSISTENCIA


class PersistenciaCine:
    def __init__(self, base_path: str = "data"):
        self.base_path = base_path
        self.ensure_directory()

    def ensure_directory(self):
        os.makedirs(self.base_path, exist_ok=True)

    def cargar_peliculas(self) -> List[Pelicula]:
        try:
            peliculas = []
            with open(f"{self.base_path}/peliculas.csv", 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    peliculas.append(Pelicula(
                        id_pelicula=int(row['id_pelicula']),
                        titulo=row['titulo'],
                        genero=row['genero'],
                        duracion_min=int(row['duracion_min'])
                    ))
            return peliculas
        except FileNotFoundError:
            return self._crear_peliculas_ejemplo()
        except Exception as e:
            print(f"Error cargando películas: {e}")
            return []

    def _crear_peliculas_ejemplo(self) -> List[Pelicula]:
        peliculas = [
            Pelicula(1, "Avatar: El Camino del Agua", "Ciencia Ficción", 192),
            Pelicula(2, "John Wick 4", "Acción", 169),
            Pelicula(3, "Super Mario Bros: La Película", "Animación", 92),
            Pelicula(4, "Titanic", "Romance", 195),
            Pelicula(5, "El Padrino", "Drama", 175),
            Pelicula(6, "Avengers: Endgame", "Superhéroes", 181),
            Pelicula(7, "Interestelar", "Ciencia Ficción", 169),
            Pelicula(8, "Toy Story", "Animación", 81)
        ]
        self.guardar_peliculas(peliculas)
        return peliculas

    def guardar_peliculas(self, peliculas: List[Pelicula]):
        try:
            with open(f"{self.base_path}/peliculas.csv", 'w', encoding='utf-8', newline='') as file:
                writer = csv.DictWriter(file, fieldnames=['id_pelicula', 'titulo', 'genero', 'duracion_min'])
                writer.writeheader()
                for pelicula in peliculas:
                    writer.writerow(asdict(pelicula))
        except Exception as e:
            print(f"Error guardando películas: {e}")

    def cargar_funciones(self) -> List[Funcion]:
        try:
            funciones = []
            with open(f"{self.base_path}/funciones.csv", 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    asientos_data = json.loads(row['asientos']) if 'asientos' in row else self._crear_asientos_vacios()
                    funciones.append(Funcion(
                        id_funcion=int(row['id_funcion']),
                        id_pelicula=int(row['id_pelicula']),
                        sala=row['sala'],
                        horario=row['horario'],
                        asientos_disponibles=int(row['asientos_disponibles']),
                        asientos=asientos_data
                    ))
            return funciones
        except FileNotFoundError:
            return self._crear_funciones_ejemplo()
        except Exception as e:
            print(f"Error cargando funciones: {e}")
            return []

    def _crear_asientos_vacios(self, filas: int = 8, columnas: int = 10) -> List[List[str]]:
        return [['L' for _ in range(columnas)] for _ in range(filas)]  # 'L' = Libre

    def _crear_funciones_ejemplo(self) -> List[Funcion]:
        funciones = []
        horarios = ["14:30", "17:00", "19:30", "22:00"]
        salas = ["Sala 1", "Sala 2", "Sala 3", "Sala VIP"]

        funcion_id = 1
        for pelicula_id in range(1, 9):  # Para cada película
            for i, horario in enumerate(horarios[:2]):  # 2 funciones por película
                sala = salas[i % len(salas)]
                asientos = self._crear_asientos_vacios()
                funciones.append(Funcion(
                    id_funcion=funcion_id,
                    id_pelicula=pelicula_id,
                    sala=sala,
                    horario=horario,
                    asientos_disponibles=80,  # 8x10 = 80 asientos
                    asientos=asientos
                ))
                funcion_id += 1

        self.guardar_funciones(funciones)
        return funciones

    def guardar_funciones(self, funciones: List[Funcion]):
        try:
            with open(f"{self.base_path}/funciones.csv", 'w', encoding='utf-8', newline='') as file:
                fieldnames = ['id_funcion', 'id_pelicula', 'sala', 'horario', 'asientos_disponibles', 'asientos']
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                for funcion in funciones:
                    data = asdict(funcion)
                    data['asientos'] = json.dumps(data['asientos'])  # Serializar matriz de asientos
                    writer.writerow(data)
        except Exception as e:
            print(f"Error guardando funciones: {e}")

    def cargar_reservas(self) -> List[Reserva]:
        try:
            with open(f"{self.base_path}/reservas.json", 'r', encoding='utf-8') as file:
                data = json.load(file)
                return [Reserva(**reserva) for reserva in data]
        except FileNotFoundError:
            return []
        except Exception as e:
            print(f"Error cargando reservas: {e}")
            return []

    def guardar_reservas(self, reservas: List[Reserva]):
        try:
            with open(f"{self.base_path}/reservas.json", 'w', encoding='utf-8') as file:
                json.dump([asdict(reserva) for reserva in reservas], file, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando reservas: {e}")


# SISTEMA PRINCIPAL DEL CINE


class SistemaCine:
    def __init__(self):
        self.console = Console()
        self.persistencia = PersistenciaCine()

        # Cargar datos
        self.peliculas: List[Pelicula] = self.persistencia.cargar_peliculas()
        self.funciones: List[Funcion] = self.persistencia.cargar_funciones()
        self.reservas: List[Reserva] = self.persistencia.cargar_reservas()

        self.ejecutando = True

    def obtener_proximo_id(self, lista: List[Any], id_field: str = "id") -> int:
        if not lista:
            return 1
        ids = [getattr(item, id_field) for item in lista]
        return max(ids) + 1

    def limpiar_pantalla(self):
        self.console.clear()

    def pausar(self, mensaje: str = "Presione ENTER para continuar..."):
        self.console.input(f"\n[dim]{mensaje}[/dim]")

    def mostrar_encabezado(self, titulo: str = ""):
        self.limpiar_pantalla()

        logo = Text()
        logo.append("CINEPLEX PRO\n", style="bold bright_magenta")
        logo.append("Sistema de Gestión de Reservas", style="bright_cyan")

        panel = Panel(
            Align.center(logo),
            style="bright_magenta",
            box=box.DOUBLE,
            padding=(1, 2)
        )
        self.console.print(panel)

        if titulo:
            self.console.print(f"\n[bold bright_cyan]{titulo}[/bold bright_cyan]")
            self.console.print(Rule(style="bright_cyan"))


    # GESTIÓN DE PELÍCULAS (CRUD)


    def gestionar_peliculas(self):
        while True:
            self.mostrar_encabezado("GESTIÓN DE PELÍCULAS")

            opciones = [
                ("1", "", "Agregar película"),
                ("2", "", "Ver todas las películas"),
                ("3", "", "Editar película"),
                ("4", "", "Eliminar película"),
                ("5", "", "Buscar por género"),
                ("0", "", "Volver al menú principal")
            ]

            menu_table = Table.grid(padding=(0, 1))
            menu_table.add_column(style="bold cyan", width=3)
            menu_table.add_column(style="yellow", width=3)
            menu_table.add_column(style="white", min_width=20)

            for num, emoji, texto in opciones:
                menu_table.add_row(num, emoji, texto)

            self.console.print(Panel(menu_table, border_style="bright_blue"))

            opcion = Prompt.ask(
                "\n[bold cyan]Seleccione una opción[/bold cyan]",
                choices=["1", "2", "3", "4", "5", "0"],
                default="0"
            )

            if opcion == "1":
                self.agregar_pelicula()
            elif opcion == "2":
                self.mostrar_peliculas()
                self.pausar()
            elif opcion == "3":
                self.editar_pelicula()
            elif opcion == "4":
                self.eliminar_pelicula()
            elif opcion == "5":
                self.buscar_peliculas_por_genero()
            elif opcion == "0":
                break

    def agregar_pelicula(self):
        self.mostrar_encabezado("AGREGAR NUEVA PELÍCULA")

        titulo = Prompt.ask("[bold white]Título de la película[/bold white]")
        if not titulo:
            self.console.print("[red]El título no puede estar vacío[/red]")
            self.pausar()
            return

        genero = Prompt.ask("[bold white]Género[/bold white]")
        duracion = IntPrompt.ask("[bold white]Duración en minutos[/bold white]", default=120)

        nueva_pelicula = Pelicula(
            id_pelicula=self.obtener_proximo_id(self.peliculas, "id_pelicula"),
            titulo=titulo,
            genero=genero,
            duracion_min=duracion
        )

        self.peliculas.append(nueva_pelicula)
        self.persistencia.guardar_peliculas(self.peliculas)

        self.console.print(f"\n[green]Película '[bold]{titulo}[/bold]' agregada exitosamente![/green]")
        self.pausar()

    def mostrar_peliculas(self, peliculas: List[Pelicula] = None):
        if peliculas is None:
            peliculas = self.peliculas

        if not peliculas:
            self.console.print("[yellow]No hay películas registradas.[/yellow]")
            return

        tabla = Table(
            title="[bold cyan]CARTELERA DE PELÍCULAS[/bold cyan]",
            show_header=True,
            header_style="bold green",
            box=box.ROUNDED
        )

        tabla.add_column("ID", style="cyan", width=6, justify="center")
        tabla.add_column("Título", style="white", min_width=25)
        tabla.add_column("Género", style="magenta", width=15)
        tabla.add_column("Duración", style="yellow", width=10, justify="center")

        for pelicula in peliculas:
            tabla.add_row(
                str(pelicula.id_pelicula),
                pelicula.titulo,
                pelicula.genero,
                f"{pelicula.duracion_min} min"
            )

        self.console.print(tabla)

    def editar_pelicula(self):
        self.mostrar_peliculas()

        id_pelicula = IntPrompt.ask("\n[bold white]ID de la película a editar[/bold white]")
        pelicula = next((p for p in self.peliculas if p.id_pelicula == id_pelicula), None)

        if not pelicula:
            self.console.print("[red]Película no encontrada[/red]")
            self.pausar()
            return

        self.mostrar_encabezado(f"EDITANDO: {pelicula.titulo}")

        nuevo_titulo = Prompt.ask("[bold white]Nuevo título[/bold white]", default=pelicula.titulo)
        nuevo_genero = Prompt.ask("[bold white]Nuevo género[/bold white]", default=pelicula.genero)
        nueva_duracion = IntPrompt.ask("[bold white]Nueva duración[/bold white]", default=pelicula.duracion_min)

        pelicula.titulo = nuevo_titulo
        pelicula.genero = nuevo_genero
        pelicula.duracion_min = nueva_duracion

        self.persistencia.guardar_peliculas(self.peliculas)
        self.console.print("[green]Película actualizada exitosamente![/green]")
        self.pausar()

    def eliminar_pelicula(self):
        if not self.peliculas:
            self.console.print("[yellow]No hay películas para eliminar.[/yellow]")
            self.pausar()
            return

        self.mostrar_peliculas()

        try:
            id_pelicula = IntPrompt.ask("\n[bold white]ID de la película a eliminar[/bold white]")
            pelicula = next((p for p in self.peliculas if p.id_pelicula == id_pelicula), None)

            if not pelicula:
                self.console.print("[red]Película no encontrada[/red]")
                self.pausar()
                return

            # Verificar si hay funciones asociadas
            funciones_asociadas = [f for f in self.funciones if f.id_pelicula == id_pelicula]
            if funciones_asociadas:
                self.console.print("\n[red]No se puede eliminar: hay funciones asociadas a esta película[/red]")
                self.console.print("[yellow]Primero debe eliminar las funciones asociadas.[/yellow]")
                self.pausar()
                return

            if Confirm.ask(f"\n[bold red]¿Está seguro de eliminar '[white]{pelicula.titulo}[/white]'?[/bold red]"):
                self.peliculas.remove(pelicula)
                self.persistencia.guardar_peliculas(self.peliculas)
                self.console.print("\n[green]Película eliminada exitosamente![/green]")

        except Exception as e:
            self.console.print(f"[red]Error al eliminar la película: {str(e)}[/red]")
        finally:
            self.pausar()

    def buscar_peliculas_por_genero(self):
        self.mostrar_encabezado("BUSCAR PELÍCULAS POR GÉNERO")

        generos = list(set(p.genero for p in self.peliculas))
        self.console.print(f"[bold white]Géneros disponibles:[/bold white] {', '.join(generos)}")

        genero_buscar = Prompt.ask("\n[bold white]Género a buscar[/bold white]")
        peliculas_filtradas = [p for p in self.peliculas if genero_buscar.lower() in p.genero.lower()]

        if peliculas_filtradas:
            self.console.print(f"\n[green]Se encontraron {len(peliculas_filtradas)} película(s):[/green]")
            self.mostrar_peliculas(peliculas_filtradas)
        else:
            self.console.print("[yellow]⚠ No se encontraron películas con ese género[/yellow]")

        self.pausar()

    # GESTIÓN DE FUNCIONES (CRUD)

    def gestionar_funciones(self):
        while True:
            self.mostrar_encabezado("GESTIÓN DE FUNCIONES")

            opciones = [
                ("1", "", "Agregar función"),
                ("2", "", "Ver todas las funciones"),
                ("3", "", "Editar función"),
                ("4", "", "Eliminar función"),
                ("0", "", "Volver al menú principal")
            ]

            menu_table = Table.grid(padding=(0, 1))
            menu_table.add_column(style="bold cyan", width=3)
            menu_table.add_column(style="yellow", width=3)
            menu_table.add_column(style="white", min_width=20)

            for num, emoji, texto in opciones:
                menu_table.add_row(num, emoji, texto)

            self.console.print(Panel(menu_table, border_style="bright_green"))

            opcion = Prompt.ask(
                "\n[bold cyan]Seleccione una opción[/bold cyan]",
                choices=["1", "2", "3", "4", "0"],
                default="0"
            )

            if opcion == "1":
                self.agregar_funcion()
            elif opcion == "2":
                self.mostrar_funciones()
                self.pausar()
            elif opcion == "3":
                self.editar_funcion()
            elif opcion == "4":
                self.eliminar_funcion()
            elif opcion == "0":
                break

    def agregar_funcion(self):
        self.mostrar_encabezado("AGREGAR NUEVA FUNCIÓN")
        self.mostrar_peliculas()

        id_pelicula = IntPrompt.ask("\n[bold white]ID de la película[/bold white]")
        pelicula = next((p for p in self.peliculas if p.id_pelicula == id_pelicula), None)

        if not pelicula:
            self.console.print("[red]Película no encontrada[/red]")
            self.pausar()
            return

        sala = Prompt.ask("[bold white]Sala[/bold white]")
        horario = Prompt.ask("[bold white]Horario (HH:MM)[/bold white]")

        nueva_funcion = Funcion(
            id_funcion=self.obtener_proximo_id(self.funciones, "id_funcion"),
            id_pelicula=id_pelicula,
            sala=sala,
            horario=horario,
            asientos_disponibles=80,
            asientos=self.persistencia._crear_asientos_vacios()
        )

        self.funciones.append(nueva_funcion)
        self.persistencia.guardar_funciones(self.funciones)

        self.console.print("\n[green]Función agregada exitosamente![/green]")
        self.console.print(f"[white]Película:[/white] {pelicula.titulo}")
        self.console.print(f"[white]Sala:[/white] {sala} | [white]Horario:[/white] {horario}")
        self.pausar()

    def mostrar_funciones(self, funciones: List[Funcion] = None):
        if funciones is None:
            funciones = self.funciones

        if not funciones:
            self.console.print("[yellow]No hay funciones programadas.[/yellow]")
            return

        tabla = Table(
            title="[bold cyan]FUNCIONES PROGRAMADAS[/bold cyan]",
            show_header=True,
            header_style="bold green",
            box=box.ROUNDED
        )

        tabla.add_column("ID", style="cyan", width=6, justify="center")
        tabla.add_column("Película", style="white", min_width=20)
        tabla.add_column("Sala", style="magenta", width=8, justify="center")
        tabla.add_column("Horario", style="yellow", width=8, justify="center")
        tabla.add_column("Asientos", style="bright_green", width=10, justify="center")

        for funcion in funciones:
            pelicula = next((p for p in self.peliculas if p.id_pelicula == funcion.id_pelicula), None)
            nombre_pelicula = pelicula.titulo if pelicula else "Desconocida"

            color_asientos = (
                "red" if funcion.asientos_disponibles == 0 else
                "yellow" if funcion.asientos_disponibles < 20 else
                "green"
            )

            tabla.add_row(
                str(funcion.id_funcion),
                nombre_pelicula,
                funcion.sala,
                funcion.horario,
                f"[{color_asientos}]{funcion.asientos_disponibles}/80[/{color_asientos}]"
            )

        self.console.print(tabla)

    def editar_funcion(self):
        self.mostrar_funciones()

        id_funcion = IntPrompt.ask("\n[bold white]ID de la función a editar[/bold white]")
        funcion = next((f for f in self.funciones if f.id_funcion == id_funcion), None)

        if not funcion:
            self.console.print("[red]Función no encontrada[/red]")
            self.pausar()
            return

        pelicula = next((p for p in self.peliculas if p.id_pelicula == funcion.id_pelicula), None)
        self.mostrar_encabezado(f"EDITANDO FUNCIÓN: {pelicula.titulo if pelicula else 'Desconocida'}")

        nueva_sala = Prompt.ask("[bold white]Nueva sala[/bold white]", default=funcion.sala)
        nuevo_horario = Prompt.ask("[bold white]Nuevo horario[/bold white]", default=funcion.horario)

        funcion.sala = nueva_sala
        funcion.horario = nuevo_horario

        self.persistencia.guardar_funciones(self.funciones)
        self.console.print("[green]Función actualizada exitosamente![/green]")
        self.pausar()

    def eliminar_funcion(self):
        self.mostrar_funciones()

        id_funcion = IntPrompt.ask("\n[bold white]ID de la función a eliminar[/bold white]")
        funcion = next((f for f in self.funciones if f.id_funcion == id_funcion), None)

        if not funcion:
            self.console.print("[red]Función no encontrada[/red]")
            self.pausar()
            return

        # Verificar si hay reservas asociadas
        reservas_asociadas = [r for r in self.reservas if r.id_funcion == id_funcion]
        if reservas_asociadas:
            self.console.print("[red]No se puede eliminar: hay reservas asociadas a esta función[/red]")
            self.pausar()
            return

        pelicula = next((p for p in self.peliculas if p.id_pelicula == funcion.id_pelicula), None)

        if Confirm.ask("\n[bold red]¿Está seguro de eliminar esta función?[/bold red]"):
            self.funciones = [f for f in self.funciones if f.id_funcion != id_funcion]
            self.persistencia.guardar_funciones(self.funciones)
            self.console.print("[green]Función eliminada exitosamente![/green]")

        self.pausar()

    # SISTEMA DE RESERVAS

    def crear_reserva(self):
        self.mostrar_encabezado("CREAR NUEVA RESERVA")
        self.mostrar_funciones()

        id_funcion = IntPrompt.ask("\n[bold white]ID de la función[/bold white]")
        funcion = next((f for f in self.funciones if f.id_funcion == id_funcion), None)

        if not funcion:
            self.console.print("[red]Función no encontrada[/red]")
            self.pausar()
            return

        if funcion.asientos_disponibles == 0:
            self.console.print("[red]Lo sentimos, esta función está completamente vendida[/red]")
            self.pausar()
            return

        pelicula = next((p for p in self.peliculas if p.id_pelicula == funcion.id_pelicula), None)

        self.console.print(f"\n[bold cyan]Película:[/bold cyan] {pelicula.titulo if pelicula else 'Desconocida'}")
        self.console.print(
            f"[bold cyan]Sala:[/bold cyan] {funcion.sala} | [bold cyan]Horario:[/bold cyan] {funcion.horario}")
        self.console.print(f"[bold cyan]Asientos disponibles:[/bold cyan] {funcion.asientos_disponibles}")

        # Selección de asientos
        asientos_seleccionados = self.seleccionar_asientos(funcion)
        if not asientos_seleccionados:
            self.console.print("[yellow]⚠ Reserva cancelada[/yellow]")
            self.pausar()
            return

        nombre_cliente = Prompt.ask("\n[bold white]Nombre del cliente[/bold white]")

        # Crear reserva
        nueva_reserva = Reserva(
            id_reserva=self.obtener_proximo_id(self.reservas, "id_reserva"),
            nombre_cliente=nombre_cliente,
            id_funcion=id_funcion,
            cantidad_boletos=len(asientos_seleccionados),
            asientos=asientos_seleccionados,
            fecha_reserva=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        # Actualizar asientos en la función
        for asiento in asientos_seleccionados:
            fila = ord(asiento[0]) - ord('A')
            columna = int(asiento[1:]) - 1
            if 0 <= fila < len(funcion.asientos) and 0 <= columna < len(funcion.asientos[0]):
                funcion.asientos[fila][columna] = 'O'  # 'O' = Ocupado

        funcion.asientos_disponibles -= len(asientos_seleccionados)

        # Guardar cambios
        self.reservas.append(nueva_reserva)
        self.persistencia.guardar_reservas(self.reservas)
        self.persistencia.guardar_funciones(self.funciones)

        # Mostrar comprobante
        self.mostrar_comprobante_reserva(nueva_reserva, funcion, pelicula)
        self.pausar()

    def seleccionar_asientos(self, funcion: Funcion) -> List[str]:
        self.console.print("\n[bold cyan]SELECCIÓN DE ASIENTOS[/bold cyan]")
        self.mostrar_mapa_asientos(funcion)

        asientos_seleccionados = []
        cantidad_boletos = IntPrompt.ask(
            "[bold white]¿Cuántos boletos desea?[/bold white]",
            default=1
        )

        if cantidad_boletos > funcion.asientos_disponibles:
            self.console.print(f"[red]Solo hay {funcion.asientos_disponibles} asientos disponibles[/red]")
            return []

        for i in range(cantidad_boletos):
            while True:
                asiento = Prompt.ask(
                    f"[bold white]Seleccione asiento {i + 1} (ej: A1, B5)[/bold white]"
                ).upper()

                # Validar formato
                if len(asiento) < 2 or not asiento[0].isalpha() or not asiento[1:].isdigit():
                    self.console.print("[red]Formato inválido. Use formato: A1, B5, etc.[/red]")
                    continue

                fila = ord(asiento[0]) - ord('A')
                columna = int(asiento[1:]) - 1

                # Validar rango
                if fila < 0 or fila >= len(funcion.asientos) or columna < 0 or columna >= len(funcion.asientos[0]):
                    self.console.print("[red]Asiento fuera de rango[/red]")
                    continue

                # Validar disponibilidad
                if funcion.asientos[fila][columna] == 'O':
                    self.console.print("[red]Asiento ya ocupado[/red]")
                    continue

                if asiento in asientos_seleccionados:
                    self.console.print("[red]Asiento ya seleccionado[/red]")
                    continue

                asientos_seleccionados.append(asiento)
                break

        # Mostrar selección final
        self.console.print(f"\n[green]Asientos seleccionados: {', '.join(asientos_seleccionados)}[/green]")

        if Confirm.ask("\n[bold]¿Confirmar selección de asientos?[/bold]"):
            return asientos_seleccionados
        else:
            return []

    def mostrar_mapa_asientos(self, funcion: Funcion):
        self.console.print("\n[bold white]          PANTALLA[/bold white]")
        self.console.print("[bold white]    " + "=" * 30 + "[/bold white]")
        self.console.print("\n[dim]     1  2  3  4  5  6  7  8  9  10[/dim]")

        for i, fila in enumerate(funcion.asientos):
            letra_fila = chr(ord('A') + i)
            fila_str = f"[bold]{letra_fila}[/bold]  "

            for j, estado in enumerate(fila):
                if estado == 'L':  # Libre
                    fila_str += "[green] □ [/green]"
                else:  # Ocupado
                    fila_str += "[red] ■ [/red]"

            # Imprimir la fila completa
            self.console.print(fila_str)

        # Leyenda debajo del mapa
        self.console.print("\n[dim]Leyenda: [green]□ Libre[/green]  [red]■ Ocupado[/red][/dim]")

    def mostrar_comprobante_reserva(self, reserva: Reserva, funcion: Funcion, pelicula: Pelicula):
        self.mostrar_encabezado("RESERVA CONFIRMADA")

        comprobante = Table(show_header=False, box=box.ROUNDED, style="bright_white")
        comprobante.add_column(style="bold cyan", width=15)
        comprobante.add_column(style="white")

        comprobante.add_row("N° Reserva", f"[bold]{reserva.id_reserva}[/bold]")
        comprobante.add_row("Cliente", reserva.nombre_cliente)
        comprobante.add_row("Película", pelicula.titulo if pelicula else "Desconocida")
        comprobante.add_row("Sala", funcion.sala)
        comprobante.add_row("Horario", funcion.horario)
        comprobante.add_row("Asientos", ", ".join(reserva.asientos))
        comprobante.add_row("Total Boletos", str(reserva.cantidad_boletos))
        comprobante.add_row("Fecha Reserva", reserva.fecha_reserva)

        panel = Panel(
            comprobante,
            title="COMPROBANTE DE RESERVA",
            border_style="bright_green",
            padding=(1, 3)
        )

        self.console.print(panel)
        self.console.print("\n[bold yellow]Presente este comprobante en taquilla[/bold yellow]")

    def mostrar_menu_principal(self):
        while True:
            self.mostrar_encabezado("MENÚ PRINCIPAL")
            opciones = [
                ("1", "", "Crear reserva"),
                ("2", "", "Gestionar películas"),
                ("3", "", "Gestionar funciones"),
                ("4", "", "Ver reservas"),
                ("0", "", "Salir")
            ]

            menu_table = Table.grid(padding=(0, 1))
            menu_table.add_column(style="bold cyan", width=3)
            menu_table.add_column(style="yellow", width=3)
            menu_table.add_column(style="white", min_width=20)

            for num, emoji, texto in opciones:
                menu_table.add_row(num, emoji, texto)

            self.console.print(Panel(menu_table, border_style="bright_blue"))

            opcion = Prompt.ask(
                "\n[bold cyan]Seleccione una opción[/bold cyan]",
                choices=["1", "2", "3", "4", "0"],
                default="0"
            )

            if opcion == "1":
                self.crear_reserva()
            elif opcion == "2":
                self.gestionar_peliculas()
            elif opcion == "3":
                self.gestionar_funciones()
            elif opcion == "4":
                if not self.reservas:
                    self.console.print("[yellow]No hay reservas registradas.[/yellow]")
                    self.pausar()
                else:
                    tabla = Table(title="[bold cyan]RESERVAS[/bold cyan]", show_header=True, header_style="bold green", box=box.ROUNDED)
                    tabla.add_column("ID", style="cyan", width=6, justify="center")
                    tabla.add_column("Cliente", style="white", min_width=20)
                    tabla.add_column("Función", style="magenta", width=10, justify="center")
                    tabla.add_column("Boletos", style="yellow", width=8, justify="center")
                    tabla.add_column("Asientos", style="bright_green", min_width=20)

                    for r in self.reservas:
                        tabla.add_row(
                            str(r.id_reserva),
                            r.nombre_cliente,
                            str(r.id_funcion),
                            str(r.cantidad_boletos),
                            ", ".join(r.asientos)
                        )

                    self.console.print(tabla)
                    if Confirm.ask("\n[bold red]¿Desea eliminar una reserva?[/bold red]"):
                        self.eliminar_reserva()
                    else:
                        self.pausar()
            elif opcion == "0":
                if Confirm.ask("\n[bold red]¿Desea salir del programa?[/bold red]"):
                    self.console.print("\n[bold green]¡Hasta luego![/bold green]")
                    break

    def eliminar_reserva(self):
        self.mostrar_encabezado("ELIMINAR RESERVA")
        if not self.reservas:
            self.console.print("[yellow]No hay reservas para eliminar.[/yellow]")
            self.pausar()
            return

        try:
            id_reserva = IntPrompt.ask("\n[bold white]ID de la reserva a eliminar[/bold white]")
            reserva = next((r for r in self.reservas if r.id_reserva == id_reserva), None)

            if not reserva:
                self.console.print("[red]Reserva no encontrada[/red]")
                self.pausar()
                return

            if not Confirm.ask(f"\n[bold red]¿Está seguro de eliminar la reserva #{id_reserva} de {reserva.nombre_cliente}?[/bold red]"):
                self.console.print("[yellow]Eliminación cancelada[/yellow]")
                self.pausar()
                return

            funcion = next((f for f in self.funciones if f.id_funcion == reserva.id_funcion), None)
            if funcion:
                for asiento in reserva.asientos:
                    try:
                        if len(asiento) < 2:
                            continue
                        fila = ord(asiento[0].upper()) - ord('A')
                        columna = int(asiento[1:]) - 1
                        if 0 <= fila < len(funcion.asientos) and 0 <= columna < len(funcion.asientos[0]):
                            funcion.asientos[fila][columna] = 'L'
                    except Exception:
                        continue
                funcion.asientos_disponibles = sum(1 for row in funcion.asientos for s in row if s == 'L')
            else:
                self.console.print("[yellow]Función asociada no encontrada; no se liberarán asientos automáticamente.[/yellow]")

            self.reservas = [r for r in self.reservas if r.id_reserva != id_reserva]
            self.persistencia.guardar_reservas(self.reservas)
            if funcion:
                self.persistencia.guardar_funciones(self.funciones)

            self.console.print(f"\n[green]Reserva #{id_reserva} eliminada correctamente.[/green]")

        except Exception as e:
            self.console.print(f"[red]Error al eliminar la reserva: {e}[/red]")
        finally:
            self.pausar()

# Añadir entrypoint
if __name__ == "__main__":
    try:
        sistema = SistemaCine()
        sistema.mostrar_menu_principal()
    except KeyboardInterrupt:
        print("\nPrograma terminado por el usuario.")
    except Exception as e:
        print(f"\nError inesperado: {e}")
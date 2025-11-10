from Cine import PersistenciaCine, Pelicula, Funcion, Reserva, SistemaCine


def test_crear_asientos_vacios(tmp_path):
    p = PersistenciaCine(base_path=str(tmp_path))
    asientos = p._crear_asientos_vacios(filas=3, columnas=4)
    assert len(asientos) == 3
    assert all(len(fila) == 4 for fila in asientos)
    assert all(c == 'L' for fila in asientos for c in fila)


def test_guardar_cargar_peliculas(tmp_path):
    p = PersistenciaCine(base_path=str(tmp_path))
    peliculas = [Pelicula(1, 'A', 'G', 100), Pelicula(2, 'B', 'G2', 90)]
    p.guardar_peliculas(peliculas)
    cargadas = p.cargar_peliculas()
    assert len(cargadas) == 2
    assert cargadas[0].titulo == 'A'
    assert cargadas[1].id_pelicula == 2


def test_guardar_cargar_funciones(tmp_path):
    p = PersistenciaCine(base_path=str(tmp_path))
    asientos = p._crear_asientos_vacios(filas=2, columnas=3)
    funciones = [Funcion(1, 1, 'Sala 1', '10:00', 6, asientos)]
    p.guardar_funciones(funciones)
    cargadas = p.cargar_funciones()
    assert len(cargadas) == 1
    assert cargadas[0].asientos_disponibles == 6
    assert cargadas[0].asientos[0][0] == 'L'


def test_guardar_cargar_reservas(tmp_path):
    p = PersistenciaCine(base_path=str(tmp_path))
    reservas = [Reserva(1, 'Juan', 1, 2, ['A1', 'A2'], '2025-10-30 12:00:00')]
    p.guardar_reservas(reservas)
    cargadas = p.cargar_reservas()
    assert len(cargadas) == 1
    assert cargadas[0].nombre_cliente == 'Juan'


def test_obtener_proximo_id():
    lista = [Pelicula(1, 'A', 'G', 100), Pelicula(3, 'B', 'G2', 90)]
    # El método no usa self, así que podemos llamarlo pasando None
    siguiente = SistemaCine.obtener_proximo_id(None, lista, 'id_pelicula')
    assert siguiente == 4

from datetime import date

from openpyxl import Workbook, load_workbook

from core import persistencia


def _empleados(tmp_path, filas):
    ruta = tmp_path / "empleados.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.append(["Legajo", "Nombre", "Area", "SaldoVacaciones", "Observaciones"])
    for f in filas:
        ws.append(f)
    wb.save(ruta)
    return ruta


def test_encuentra_legajo_cargado_como_texto_y_con_columnas_extra(tmp_path):
    ruta = _empleados(tmp_path, [["1001", "Ana Gomez", "Administracion", 14, "turno tarde"]])
    emp = persistencia.obtener_empleado(1001, ruta)
    assert emp == {"legajo": 1001, "nombre": "Ana Gomez", "area": "Administracion", "saldo": 14}


def test_saldo_vacio_cuenta_como_cero(tmp_path):
    ruta = _empleados(tmp_path, [[1002, "Bruno Diaz", "Ventas", None]])
    assert persistencia.obtener_empleado(1002, ruta)["saldo"] == 0


def test_legajo_inexistente(tmp_path):
    ruta = _empleados(tmp_path, [[1001, "Ana Gomez", "Administracion", 14]])
    assert persistencia.obtener_empleado(9999, ruta) is None


def test_actualizar_saldo(tmp_path):
    ruta = _empleados(tmp_path, [[1001, "Ana", "Adm", 14], ["1002", "Bruno", "Ventas", 8]])
    persistencia.actualizar_saldo(1002, 3, ruta)
    assert persistencia.obtener_empleado(1002, ruta)["saldo"] == 3
    assert persistencia.obtener_empleado(1001, ruta)["saldo"] == 14


def test_id_de_solicitud_no_salta_con_filas_vacias(tmp_path):
    ruta = tmp_path / "solicitudes.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.append(["ID", "Legajo", "FechaInicio", "Dias", "Estado", "FechaSolicitud"])
    ws.append([1, 1001, "01/12/2026", 3, "Aprobada", "20/11/2026 10:00"])
    ws["A10"].number_format = "0"  # fila vacia con formato, como deja Excel
    wb.save(ruta)

    nuevo = persistencia.registrar_solicitud(1001, date(2026, 12, 20), 5, "Aprobada", ruta)
    assert nuevo == 2
    filas = [f for f in load_workbook(ruta).active.iter_rows(min_row=2, values_only=True) if f[0]]
    assert [f[0] for f in filas] == [1, 2]

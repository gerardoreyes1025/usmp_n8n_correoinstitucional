import gspread
import json
import sys

class SistemaReseteo:
    def __init__(self):
        self.credentials_file = "gothic-bastion-471521-q1-e3e7846cdd82.json"
        self.spreadsheet_name = "Test_n8n"
        self.worksheet_name = "Hoja 1"

        self.gc = gspread.service_account(filename=self.credentials_file)
        self.sh = self.gc.open(self.spreadsheet_name)
        self.ws = self.sh.worksheet(self.worksheet_name)

    def buscar_ultima_fila_por_dni(self, dni_buscado):
        filas = self.ws.get_all_values()
        try:
            idx_dni = filas[0].index('DNI')
        except ValueError:
            print("No se encontró la columna 'DNI' en la hoja.")
            return None

        filas_con_dni = [fila for fila in filas[1:] if len(fila) > idx_dni and fila[idx_dni] == dni_buscado]

        if not filas_con_dni:
            print(f"No se encontró ninguna fila con DNI = {dni_buscado}")
            return None

        ultima_fila = filas_con_dni[-1]

        fila_dict = {}
        for i, col_name in enumerate(filas[0]):
            valor = ultima_fila[i] if i < len(ultima_fila) else ""
            fila_dict[col_name] = valor

        print(json.dumps(fila_dict, ensure_ascii=False, indent=2))
        return fila_dict

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python lastuser.py <DNI>")
        sys.exit(1)

    dni_a_buscar = sys.argv[1]
    sistema = SistemaReseteo()
    sistema.buscar_ultima_fila_por_dni(dni_a_buscar)
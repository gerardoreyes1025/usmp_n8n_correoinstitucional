#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Reseteo de Correo Institucional
Universidad San Martín de Porres

Conecta Google Forms → Google Sheets → MySQL → Genera Reporte
"""

import gspread
from oauth2client.service_account import ServiceAccountCredentials
import mysql.connector
from datetime import datetime, date
import pandas as pd
import json
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')


class SistemaReseteo:
    def __init__(self):
        # Configuración - AJUSTA ESTOS VALORES
        self.credentials_file = "gothic-bastion-471521-q1-e3e7846cdd82.json"  # Archivo descargado de Google
        self.spreadsheet_name = "Reseteo_correos_usmp"  # Nombre de tu hoja de Google Sheets
        self.worksheet_name = "Respuestas de formulario 1"  # Nombre de la hoja de trabajo
        
        # Configuración MySQL (usando tu función)
        self.mysql_config = {
            'host': "204.236.249.180",
            'port': 3306,
            'user': "gramos",
            'password': "Iniciousmp2025*",
            'database': "sap"
        }
    
    def create_connection(self):
        """Crea conexión a MySQL usando tu configuración"""
        try:
            connection = mysql.connector.connect(**self.mysql_config)
            print("✅ Conexión a MySQL exitosa")
            return connection
        except mysql.connector.Error as e:
            print(f"❌ Error conectando a MySQL: {e}")
            return None
    
    def conectar_google_sheets(self):
        """Conecta a Google Sheets"""
        try:
            # Verificar que existe el archivo de credenciales
            if not os.path.exists(self.credentials_file):
                print(f"❌ Archivo {self.credentials_file} no encontrado")
                print("📥 Descarga las credenciales desde Google Cloud Console")
                return None
            
            print(f"✅ Archivo de credenciales encontrado: {self.credentials_file}")
            
            # Configurar scope para Google Sheets
            scope = [
                "https://spreadsheets.google.com/feeds",
                "https://www.googleapis.com/auth/drive"
            ]
            
            # Autenticar con Google
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                self.credentials_file, scope
            )
            client = gspread.authorize(creds)
            
            print("✅ Autenticación con Google exitosa")
            
            # Listar todas las hojas disponibles para debug
            try:
                spreadsheets = client.openall()
                print(f"📋 Hojas disponibles: {[s.title for s in spreadsheets]}")
            except Exception as e:
                print(f"⚠️ No se pudieron listar las hojas: {e}")
            
            # Intentar abrir la hoja específica
            try:
                spreadsheet = client.open(self.spreadsheet_name)
                print(f"✅ Hoja encontrada: {self.spreadsheet_name}")
            except gspread.SpreadsheetNotFound:
                print(f"❌ Hoja '{self.spreadsheet_name}' no encontrada")
                print("📋 Hojas disponibles:")
                try:
                    for sheet in client.openall():
                        print(f"  - {sheet.title}")
                except:
                    print("  No se pudieron listar las hojas")
                return None
            
            # Intentar abrir la hoja de trabajo específica
            try:
                worksheet = spreadsheet.worksheet(self.worksheet_name)
                print(f"✅ Hoja de trabajo encontrada: {self.worksheet_name}")
            except gspread.WorksheetNotFound:
                print(f"❌ Hoja de trabajo '{self.worksheet_name}' no encontrada")
                print("📋 Hojas de trabajo disponibles:")
                try:
                    for ws in spreadsheet.worksheets():
                        print(f"  - {ws.title}")
                except:
                    print("  No se pudieron listar las hojas de trabajo")
                return None
            
            print(f"✅ Conectado exitosamente a Google Sheets")
            return worksheet
            
        except Exception as e:
            print(f"❌ Error conectando a Google Sheets: {e}")
            print(f"🔍 Detalles del error: {type(e).__name__}")
            return None
    
    def obtener_respuestas_hoy(self, worksheet):
        """Obtiene las respuestas del formulario de hoy"""
        try:
            # Obtener todos los registros
            records = worksheet.get_all_records()
            
            # Filtrar solo los de hoy
            hoy = date.today()
            respuestas_hoy = []
            
            print(f"📊 Total de registros en la hoja: {len(records)}")
            
            for record in records:
                # Buscar campo de fecha/timestamp
                fecha_field = None
                for field in record.keys():
                    if 'timestamp' in field.lower() or 'fecha' in field.lower():
                        fecha_field = field
                        break
                
                if fecha_field:
                    fecha_str = record[fecha_field]
                    try:
                        # Convertir string a fecha (ajustar formato según Google Forms)
                        if '/' in fecha_str:
                            fecha = datetime.strptime(fecha_str.split()[0], '%m/%d/%Y').date()
                        else:
                            fecha = datetime.strptime(fecha_str.split()[0], '%Y-%m-%d').date()
                        
                        if fecha == hoy:
                            respuestas_hoy.append(record)
                    except Exception as e:
                        print(f"⚠️ Error procesando fecha: {fecha_str} - {e}")
                        continue
                else:
                    # Si no hay campo de fecha, asumir que es de hoy
                    respuestas_hoy.append(record)
            
            print(f"📊 Respuestas de hoy: {len(respuestas_hoy)}")
            return respuestas_hoy
            
        except Exception as e:
            print(f"❌ Error obteniendo respuestas: {e}")
            return []
    #aca
    def obtener_codigosap_por_dni(self, cursor, dni):
        """Obtiene CODIGOSAP desde documentoidentidad para administrativo o docente"""
        try:
            query = """
                SELECT CODIGOSAP
                FROM documentoidentidad
                WHERE NUMERO = %s
            """
            cursor.execute(query, (dni,))
            resultados = cursor.fetchall()
            codigosap_list = [row[0] for row in resultados if row[0]]
            print(f"🔍 CODIGOSAP encontrados para DNI {dni} en documentoidentidad: {codigosap_list}")
            return codigosap_list
        except Exception as e:
            print(f"❌ Error buscando CODIGOSAP en documentoidentidad: {e}")
            return []

    #
    def buscar_emails_en_mysql(self, cursor, codigosap_list, tipo_usuario, dni):
        """Busca emails en tabla email para una lista de CODIGOSAP o con LIKE para alumno"""
        try:
            if tipo_usuario == 'alumno':
                # Para alumno, buscar con LIKE para cubrir ceros a la izquierda
                query = """
                    SELECT CODIGOSAP, email
                    FROM email
                    WHERE CODIGOSAP LIKE %s
                """
                dni_like = f"%{dni}%"
                cursor.execute(query, (dni_like,))
                resultados = cursor.fetchall()
                print(f"🔍 Emails encontrados para DNI LIKE '{dni_like}': {[r[1] for r in resultados]}")
                return resultados
            else:
                # Para administrativo y docente, buscar con IN usando codigosap_list
                if not codigosap_list:
                    return []
                format_strings = ','.join(['%s'] * len(codigosap_list))
                query = f"""
                    SELECT CODIGOSAP, email
                    FROM email
                    WHERE CODIGOSAP IN ({format_strings})
                """
                cursor.execute(query, tuple(codigosap_list))
                resultados = cursor.fetchall()
                print(f"🔍 Emails encontrados para CODIGOSAP {codigosap_list}: {[r[1] for r in resultados]}")
                return resultados
        except Exception as e:
            print(f"❌ Error buscando emails en MySQL: {e}")
            return []
    def buscar_telefonos_en_mysql(self, cursor, codigosap_list, tipo_usuario, dni):
        """Busca teléfonos en tabla telefono para una lista de CODIGOSAP o con LIKE para alumno"""
        try:
            if tipo_usuario == 'alumno':
                query = """
                    SELECT NUMERO
                    FROM telefono
                    WHERE CODIGOSAP LIKE %s
                """
                dni_like = f"%{dni}%"
                cursor.execute(query, (dni_like,))
                resultados = cursor.fetchall()
                telefonos = [row[0] for row in resultados if row[0]]
                print(f"🔍 Teléfonos encontrados para DNI LIKE '{dni_like}': {telefonos}")
                return telefonos
            else:
                if not codigosap_list:
                    return []
                format_strings = ','.join(['%s'] * len(codigosap_list))
                query = f"""
                    SELECT NUMERO
                    FROM telefono
                    WHERE CODIGOSAP IN ({format_strings})
                """
                cursor.execute(query, tuple(codigosap_list))
                resultados = cursor.fetchall()
                telefonos = [row[0] for row in resultados if row[0]]
                print(f"🔍 Teléfonos encontrados para CODIGOSAP {codigosap_list}: {telefonos}")
                return telefonos
        except Exception as e:
            print(f"❌ Error buscando teléfonos en MySQL: {e}")
            return []
    def validar_solicitud(self, cursor, solicitud):
        """Valida una solicitud contra la base de datos"""
        try:
            dni = str(solicitud.get('DNI', '')).strip()
            correo_institucional_form = str(solicitud.get('Correo institucional a resetear', '')).strip()
            correo_personal_form = str(solicitud.get('Correo personal brindado al momento de matricularse', '')).strip()
            telefono_form = str(solicitud.get('Teléfono brindado al momento de matricularse', '')).strip()
            tipousuario_form = str(solicitud.get('Tipo usuario', '')).strip().lower()
            
            print(f"\n🔍 Validando solicitud:")
            print(f"  DNI: {dni}")
            print(f"  Tipo usuario: {tipousuario_form}")
            print(f"  Correo institucional: {correo_institucional_form}")
            print(f"  Correo personal: {correo_personal_form}")
            print(f"  Teléfono: {telefono_form}")
            
            if not all([dni, correo_institucional_form, correo_personal_form, telefono_form, tipousuario_form]):
                return {
                    'valido': False,
                    'motivo': 'Faltan campos obligatorios (DNI, correo institucional, correo personal, teléfono, tipo usuario)',
                    'datos_bd': None
                }
            
            codigosap_list = []
            if tipousuario_form == 'alumno':
                # Para alumno no obtenemos codigosap, usamos dni para LIKE
                codigosap_list = []
            elif tipousuario_form in ['administrativo', 'docente']:
                codigosap_list = self.obtener_codigosap_por_dni(cursor, dni)
                if not codigosap_list:
                    return {
                        'valido': False,
                        'motivo': f'No se encontró CODIGOSAP para DNI {dni} en documentoidentidad',
                        'datos_bd': None
                    }
            else:
                return {
                    'valido': False,
                    'motivo': f'Tipo usuario no válido: {tipousuario_form}',
                    'datos_bd': None
                }
            
            resultados_emails = self.buscar_emails_en_mysql(cursor, codigosap_list, tipousuario_form, dni)
            if not resultados_emails:
                return {
                    'valido': False,
                    'motivo': 'No se encontraron emails asociados al usuario',
                    'datos_bd': None
                }
            
            correos_institucionales = []
            correos_personales = []
            for resultado in resultados_emails:
                email = resultado[1]
                if email:
                    if email.lower().endswith('@usmp.pe'):
                        correos_institucionales.append(email.lower())
                    else:
                        correos_personales.append(email.lower())
            
            print(f"  Correos institucionales encontrados: {correos_institucionales}")
            print(f"  Correos personales encontrados: {correos_personales}")
            
            if correo_institucional_form.lower() not in correos_institucionales:
                return {
                    'valido': False,
                    'motivo': f'Correo institucional no coincide. Encontrados: {correos_institucionales}',
                    'datos_bd': resultados_emails
                }
            
            if correo_personal_form.lower() not in correos_personales:
                return {
                    'valido': False,
                    'motivo': f'Correo personal no coincide. Encontrados: {correos_personales}',
                    'datos_bd': resultados_emails
                }
            
            telefonos_bd = self.buscar_telefonos_en_mysql(cursor, codigosap_list, tipousuario_form, dni)
            if telefono_form not in telefonos_bd:
                return {
                    'valido': False,
                    'motivo': f'Teléfono no coincide. Encontrados: {telefonos_bd}',
                    'datos_bd': resultados_emails
                }
            
            return {
                'valido': True,
                'motivo': 'Validación exitosa',
                'datos_bd': resultados_emails,
                'correo_institucional': correo_institucional_form,
                'correo_personal': correo_personal_form,
                'telefono': telefono_form,
                'tipo_usuario': tipousuario_form
            }
            
        except Exception as e:
            print(f"❌ Error validando solicitud: {e}")
            return {
                'valido': False,
                'motivo': f'Error de validación: {str(e)}',
                'datos_bd': None
            }
    
    def procesar_solicitudes(self, respuestas):
        """Procesa todas las solicitudes"""
        # Conectar a MySQL
        connection = self.create_connection()
        if not connection:
            return None
        
        cursor = connection.cursor()
        
        resultados = {
            'aprobados': [],
            'rechazados': [],
            'errores': []
        }
        
        try:
            for i, solicitud in enumerate(respuestas, 1):
                print(f"\n📋 Procesando solicitud {i}/{len(respuestas)}")
                
                # Validar solicitud
                validacion = self.validar_solicitud(cursor, solicitud)
                
                if validacion['valido']:
                    resultados['aprobados'].append({
                        'solicitud': solicitud,
                        'validacion': validacion,
                        'fecha_procesamiento': datetime.now()
                    })
                    print(f"✅ APROBADO")
                else:
                    resultados['rechazados'].append({
                        'solicitud': solicitud,
                        'validacion': validacion,
                        'fecha_procesamiento': datetime.now()
                    })
                    print(f"❌ RECHAZADO: {validacion['motivo']}")
        
        except Exception as e:
            print(f"❌ Error procesando solicitudes: {e}")
            resultados['errores'].append({
                'error': str(e),
                'fecha': datetime.now()
            })
        
        finally:
            cursor.close()
            connection.close()
        
        return resultados
    
    def generar_reporte(self, resultados):
        """Genera reporte en Excel"""
        try:
            fecha_hoy = date.today().strftime('%Y-%m-%d')
            filename = f"reporte_reseteo_{fecha_hoy}.xlsx"
            
            # Crear DataFrames
            df_aprobados = pd.DataFrame()
            df_rechazados = pd.DataFrame()
            
            # Procesar aprobados
            if resultados['aprobados']:
                aprobados_data = []
                for item in resultados['aprobados']:
                    solicitud = item['solicitud']
                    validacion = item['validacion']
                    aprobados_data.append({
                        'DNI': str(solicitud.get('DNI', '')),
                        'Correo Institucional': validacion['correo_institucional'],
                        'Correo Personal': validacion['correo_personal'],
                        'Teléfono': validacion.get('telefono', ''),
                        'Estado': 'APROBADO',
                        'Fecha Procesamiento': item['fecha_procesamiento']
                    })
                df_aprobados = pd.DataFrame(aprobados_data)
            
            # Procesar rechazados
            if resultados['rechazados']:
                rechazados_data = []
                for item in resultados['rechazados']:
                    solicitud = item['solicitud']
                    validacion = item['validacion']
                    rechazados_data.append({
                        'DNI': str(solicitud.get('DNI', '')),
                        'Correo Institucional': str(solicitud.get('Correo institucional a resetear', '')),
                        'Correo Personal': str(solicitud.get('Correo personal brindado al momento de matricularse', '')),
                        'Teléfono': str(solicitud.get('Teléfono brindado al momento de matricularse', '')),
                        'Estado': 'RECHAZADO',
                        'Motivo': validacion['motivo'],
                        'Fecha Procesamiento': item['fecha_procesamiento']
                    })
                df_rechazados = pd.DataFrame(rechazados_data)
            
            # Crear archivo Excel
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                if not df_aprobados.empty:
                    df_aprobados.to_excel(writer, sheet_name='Aprobados', index=False)
                if not df_rechazados.empty:
                    df_rechazados.to_excel(writer, sheet_name='Rechazados', index=False)
                
                # Crear resumen
                resumen_data = {
                    'Métrica': ['Total Solicitudes', 'Aprobados', 'Rechazados', 'Errores'],
                    'Cantidad': [
                        len(resultados['aprobados']) + len(resultados['rechazados']),
                        len(resultados['aprobados']),
                        len(resultados['rechazados']),
                        len(resultados['errores'])
                    ]
                }
                df_resumen = pd.DataFrame(resumen_data)
                df_resumen.to_excel(writer, sheet_name='Resumen', index=False)
            
            print(f"✅ Reporte generado: {filename}")
            return filename
            
        except Exception as e:
            print(f"❌ Error generando reporte: {e}")
            return None

    def conectar_worksheet_salida(self):
        """Conecta al Google Sheet de salida 'Test_n8n' y su hoja 'Reporte'"""
        try:
            # Reusar autenticación
            scope = [
                "https://spreadsheets.google.com/feeds",
                "https://www.googleapis.com/auth/drive"
            ]
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                self.credentials_file, scope
            )
            client = gspread.authorize(creds)
            
            spreadsheet_name_salida = "Test_n8n"
            worksheet_name_salida = "Hoja 1"  # Ajusta el nombre de la hoja de salida
            
            spreadsheet = client.open(spreadsheet_name_salida)
            worksheet = spreadsheet.worksheet(worksheet_name_salida)
            
            print(f"✅ Conectado a hoja de salida: {spreadsheet_name_salida} / {worksheet_name_salida}")
            return worksheet
        except Exception as e:
            print(f"❌ Error conectando a hoja de salida: {e}")
            return None
    def actualizar_hoja_salida(self, worksheet_salida, resultados):
        """Actualiza la hoja de salida con los resultados procesados"""
        try:
            # Preparar filas para añadir
            filas = []
            # Cabecera (si quieres añadirla solo si la hoja está vacía)
            # Puedes verificar si la hoja está vacía con worksheet_salida.get_all_values()
            # Aquí asumimos que la hoja ya tiene cabecera
            
            # Añadir aprobados
            for item in resultados['aprobados']:
                solicitud = item['solicitud']
                validacion = item['validacion']
                fila = [
                    str(solicitud.get('DNI', '')),
                    validacion.get('correo_institucional', ''),
                    validacion.get('correo_personal', ''),
                    validacion.get('telefono', ''),
                    'APROBADO',
                    item['fecha_procesamiento'].strftime('%Y-%m-%d %H:%M:%S'),
                    validacion.get('tipo_usuario', '')
                ]
                filas.append(fila)
            
            # Añadir rechazados
            for item in resultados['rechazados']:
                solicitud = item['solicitud']
                validacion = item['validacion']
                fila = [
                    str(solicitud.get('DNI', '')),
                    str(solicitud.get('Correo institucional a resetear', '')),
                    str(solicitud.get('Correo personal brindado al momento de matricularse', '')),
                    str(solicitud.get('Teléfono brindado al momento de matricularse', '')),
                    'RECHAZADO',
                    item['fecha_procesamiento'].strftime('%Y-%m-%d %H:%M:%S'),
                    str(validacion.get('motivo', ''))
                ]
                filas.append(fila)
            
            if not filas:
                print("ℹ️ No hay filas para añadir a la hoja de salida")
                return
            
            # Añadir filas al final
            worksheet_salida.append_rows(filas, value_input_option='USER_ENTERED')
            print(f"✅ Se añadieron {len(filas)} filas a la hoja de salida")
        
        except Exception as e:
            print(f"❌ Error actualizando hoja de salida: {e}")


    def ejecutar_sistema(self):
        """Ejecuta el sistema completo"""
        print("🚀 SISTEMA DE RESETEO DE CORREO INSTITUCIONAL")
        print("Universidad San Martín de Porres")
        print("=" * 60)
        
        # 1. Conectar a Google Sheets
        worksheet = self.conectar_google_sheets()
        if not worksheet:
            return False
        
        # 2. Obtener respuestas de hoy
        respuestas = self.obtener_respuestas_hoy(worksheet)
        if not respuestas:
            print("📝 No hay respuestas de hoy para procesar")
            return True
        
        # 3. Procesar solicitudes
        resultados = self.procesar_solicitudes(respuestas)
        if not resultados:
            return False
        
        # # 4. Generar reporte
        # filename = self.generar_reporte(resultados)
        
        # # 5. Resumen final
        # print("\n" + "=" * 60)
        # print("📊 RESUMEN DEL PROCESAMIENTO")
        # print("=" * 60)
        # print(f"Total solicitudes: {len(respuestas)}")
        # print(f"Aprobados: {len(resultados['aprobados'])}")
        # print(f"Rechazados: {len(resultados['rechazados'])}")
        # print(f"Errores: {len(resultados['errores'])}")
        # if filename:
        #     print(f"Reporte: {filename}")
        
        # return True

        # 4. Conectar a hoja de salida y actualizar
        worksheet_salida = self.conectar_worksheet_salida()
        if worksheet_salida:
            self.actualizar_hoja_salida(worksheet_salida, resultados)
        else:
            print("⚠️ No se pudo conectar a la hoja de salida, no se actualizará el reporte en línea")
        
        # 5. Resumen final
        print("\n" + "=" * 60)
        print("📊 RESUMEN DEL PROCESAMIENTO")
        print("=" * 60)
        print(f"Total solicitudes: {len(respuestas)}")
        print(f"Aprobados: {len(resultados['aprobados'])}")
        print(f"Rechazados: {len(resultados['rechazados'])}")
        print(f"Errores: {len(resultados['errores'])}")
        
        return True

def main():
    """Función principal"""
    sistema = SistemaReseteo()
    success = sistema.ejecutar_sistema()
    
    if success:
        print("\n✅ Sistema ejecutado exitosamente")
    else:
        print("\n❌ Error en el sistema")

if __name__ == "__main__":
    main() 
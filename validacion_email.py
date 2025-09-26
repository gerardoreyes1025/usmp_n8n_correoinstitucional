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
        # self.worksheet_name = "Respuestas de formulario 1"  # Nombre de la hoja de trabajo
        self.worksheet_name = "Respuestas de correo"  # Nombre de la hoja de trabajo en inglés

        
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
                FROM persona
                WHERE DNI = %s AND VIGENCIA >= 1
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
    def buscar_alumnos_en_mysql(self, cursor, dni):
        """Busca CODIGOSAP en tabla alumno para un DNI dado"""
        try:
            query = """
                SELECT CODIGOSAP
                FROM documentoidentidad
                WHERE (
                    CODIGOSAP LIKE '0020%'
                    OR CODIGOSAP LIKE '0000%'
                    OR CODIGOSAP LIKE '00300%'
                )
                AND VIGENCIA >= 1
                AND CODIGOTIPODOCUMENTO = '03'                
                AND NUMERO = %s
            """
            # dni_param = f"%{dni}%"
            # cursor.execute(query, (dni_param,))
            cursor.execute(query, (dni,))
            resultados = cursor.fetchall()
            codigosap_list = [row[0] for row in resultados if row[0]]
            print(f"🔍 CODIGOSAP encontrados para DNI {dni} en alumno: {codigosap_list}")
            return codigosap_list
        except Exception as e:
            print(f"❌ Error buscando CODIGOSAP en alumno: {e}")
            return []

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
            # correo_personal_form = str(solicitud.get('Correo personal brindado al momento de matricularse', '')).strip()
            correo_personal_form = str(solicitud.get('Correo origen', '')).strip()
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
                # codigosap_list = []
                codigosap_list = self.buscar_alumnos_en_mysql(cursor, dni)
                if not codigosap_list:
                    return {
                        'valido': False,
                        'motivo': f'No se encontró CODIGOSAP para DNI {dni} en alumno',
                        'datos_bd': None
                    }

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
                    'motivo': f'Correo institucional no coincide.',
                    'datos_bd': resultados_emails
                }
            
            if correo_personal_form.lower() not in correos_personales:
                return {
                    'valido': False,
                    'motivo': f'Correo personal no coincide.',
                    'datos_bd': resultados_emails
                }
            
            telefonos_bd = self.buscar_telefonos_en_mysql(cursor, codigosap_list, tipousuario_form, dni)
            if telefono_form not in telefonos_bd:
                return {
                    'valido': False,
                    'motivo': f'Teléfono no coincide.',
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
    
    # def procesar_solicitudes(self, respuestas):
    #     """Procesa todas las solicitudes"""
    #     # Conectar a MySQL
    #     connection = self.create_connection()
    #     if not connection:
    #         return None
        
    #     cursor = connection.cursor()
        
    #     resultados = {
    #         'aprobados': [],
    #         'rechazados': [],
    #         'errores': []
    #     }
        
    #     try:
    #         for i, solicitud in enumerate(respuestas, 1):
    #             print(f"\n📋 Procesando solicitud {i}/{len(respuestas)}")
                
    #             # Validar solicitud
    #             validacion = self.validar_solicitud(cursor, solicitud)
                
    #             if validacion['valido']:
    #                 resultados['aprobados'].append({
    #                     'solicitud': solicitud,
    #                     'validacion': validacion,
    #                     'fecha_procesamiento': datetime.now()
    #                 })
    #                 print(f"✅ APROBADO")
    #             else:
    #                 resultados['rechazados'].append({
    #                     'solicitud': solicitud,
    #                     'validacion': validacion,
    #                     'fecha_procesamiento': datetime.now()
    #                 })
    #                 print(f"❌ RECHAZADO: {validacion['motivo']}")
        
    #     except Exception as e:
    #         print(f"❌ Error procesando solicitudes: {e}")
    #         resultados['errores'].append({
    #             'error': str(e),
    #             'fecha': datetime.now()
    #         })
        
    #     finally:
    #         cursor.close()
    #         connection.close()
        
    #     return resultados
    
    def procesar_solicitudes(self, respuestas, worksheet_salida):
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
                dni = str(solicitud.get('DNI', '')).strip()
                if not dni:
                    resultados['rechazados'].append({
                        'solicitud': solicitud,
                        'validacion': {'valido': False, 'motivo': 'DNI vacío', 'datos_bd': None},
                        'fecha_procesamiento': datetime.now()
                    })
                    print("❌ RECHAZADO: DNI vacío")
                    continue
                
                estado_lima = self.obtener_estado_lima_por_dni(worksheet_salida, dni)
                print(f"  Estado_Lima actual para DNI {dni}: {estado_lima}")
                
                # Solo procesar si estado_lima es None o 'cerrado'
                if estado_lima and estado_lima.lower() not in ['cerrado']:
                    # No procesar, rechazar con motivo
                    motivo = f"Última solicitud con Estado_Lima '{estado_lima}', no se procesa nueva solicitud"
                    resultados['rechazados'].append({
                        'solicitud': solicitud,
                        'validacion': {'valido': False, 'motivo': motivo, 'datos_bd': None},
                        'fecha_procesamiento': datetime.now()
                    })
                    mensaje = {
                        "correo": f"Solicitud RECHAZADA: {validacion['motivo']} \n \n Respuesta automática, no responder."
                    }
                    print(json.dumps(mensaje, indent=2))
                    # print(f"❌ RECHAZADO: {motivo}")
                    continue
                
                # Si pasa la validación de estado_lima, validar datos con BD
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
                    mensaje = {
                        "correo": f"Solicitud RECHAZADA: {validacion['motivo']} \n \n Respuesta automática, no responder."
                    }
                    print(json.dumps(mensaje, indent=2))

                    # print(f"❌ RECHAZADO: {validacion['motivo']}")
        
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
                        'Correo Personal': str(solicitud.get('Correo origen', '')),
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

    # def conectar_worksheet_salida(self):
    #     """Conecta al Google Sheet de salida 'Test_n8n' y su hoja 'Reporte'"""
    #     try:
    #         # Reusar autenticación
    #         scope = [
    #             "https://spreadsheets.google.com/feeds",
    #             "https://www.googleapis.com/auth/drive"
    #         ]
    #         creds = ServiceAccountCredentials.from_json_keyfile_name(
    #             self.credentials_file, scope
    #         )
    #         client = gspread.authorize(creds)
            
    #         spreadsheet_name_salida = "Test_n8n"
    #         worksheet_name_salida = "Correo"  # Ajusta el nombre de la hoja de salida
            
    #         spreadsheet = client.open(spreadsheet_name_salida)
    #         worksheet = spreadsheet.worksheet(worksheet_name_salida)
            
    #         print(f"✅ Conectado a hoja de salida: {spreadsheet_name_salida} / {worksheet_name_salida}")
    #         return worksheet
    #     except Exception as e:
    #         print(f"❌ Error conectando a hoja de salida: {e}")
    #         return None

    def conectar_worksheet_salida(self):
        try:
            scope = [
                "https://spreadsheets.google.com/feeds",
                "https://www.googleapis.com/auth/drive"
            ]
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                self.credentials_file, scope
            )
            client = gspread.authorize(creds)
            
            spreadsheet_name_salida = "Test_n8n"
            worksheet_name_salida = "General"  # Cambiado a 'General'
            
            spreadsheet = client.open(spreadsheet_name_salida)
            worksheet = spreadsheet.worksheet(worksheet_name_salida)
            
            print(f"✅ Conectado a hoja de salida: {spreadsheet_name_salida} / {worksheet_name_salida}")
            return worksheet
        except Exception as e:
            print(f"❌ Error conectando a hoja de salida: {e}")
            return None

    def obtener_estado_lima_por_dni(self, worksheet_salida, dni):
        """Obtiene el último Estado_Lima para un DNI dado en la hoja General"""
        try:
            # Obtener todos los registros (incluyendo cabecera)
            registros = worksheet_salida.get_all_records()
            # Filtrar registros con el DNI dado
            registros_dni = [r for r in registros if str(r.get('DNI', '')).strip() == dni]
            if not registros_dni:
                return None  # No hay solicitudes previas
            # Ordenar por ID para obtener la última solicitud
            registros_dni.sort(key=lambda x: int(x.get('ID', 0)), reverse=True)
            ultimo_estado = registros_dni[0].get('Estado_Lima', '').strip().lower()
            return ultimo_estado
        except Exception as e:
            print(f"❌ Error obteniendo Estado_Lima para DNI {dni}: {e}")
            return None

    def obtener_ultimo_id(self, worksheet_salida):
        """Obtiene el último ID numérico usado en la hoja General"""
        try:
            ids = worksheet_salida.col_values(1)  # Columna ID
            ids_numericos = []
            for id_str in ids[1:]:  # Omitir cabecera
                try:
                    ids_numericos.append(int(id_str))
                except:
                    continue
            if not ids_numericos:
                return 0
            return max(ids_numericos)
        except Exception as e:
            print(f"❌ Error obteniendo último ID: {e}")
            return 0



###
    #Obtener cantidad de filas
    def obtener_cantidad_filas(self, worksheet):
        """Obtiene la cantidad de filas con datos, excluyendo la cabecera"""
        try:
            valores = worksheet.get_all_values()
            if len(valores) <= 1:
                return 0
            return len(valores) - 1  # Excluye cabecera
        except Exception as e:
            print(f"❌ Error obteniendo cantidad de filas: {e}")
            return 0
    def obtener_marca_temporal_por_dni(self, worksheet_salida, dni):
        """Obtiene la última marca temporal registrada para un DNI en la hoja de salida"""
        try:
            registros = worksheet_salida.get_all_records()
            registros_dni = [r for r in registros if str(r.get('DNI', '')).strip() == dni]
            if not registros_dni:
                return None
            # Ordenar por ID para obtener la última solicitud
            registros_dni.sort(key=lambda x: int(x.get('ID', 0)), reverse=True)
            ultima_marca = registros_dni[0].get('FechaSolicitud', '').strip()
            return ultima_marca
        except Exception as e:
            print(f"❌ Error obteniendo marca temporal para DNI {dni}: {e}")
            return None

    # Actualizar campos en sistema_reseteo.py
    # def actualizar_hoja_salida(self, worksheet_salida, resultados):
    #     """Actualiza la hoja de salida con ID incremental y fechas de solicitud y procesamiento"""
    #     try:
    #         # Verificar cabecera
    #         primera_fila = worksheet_salida.row_values(1)
    #         cabecera_esperada = ['ID', 'DNI', 'Correo Institucional', 'Correo Personal', 'FechaSolicitud', 'Fecha Procesamiento', 'Estado', 'Tipo/Motivo', 'Origen']
            
    #         if not primera_fila or primera_fila[0].strip().lower() != 'id':
    #             worksheet_salida.clear()
    #             worksheet_salida.append_row(cabecera_esperada, value_input_option='USER_ENTERED')
    #             print("ℹ️ Cabecera añadida a la hoja de salida")
            
    #         # Leer IDs existentes para saber el último
    #         ids_existentes = worksheet_salida.col_values(1)
    #         ids_existentes_set = set(ids_existentes[1:])  # Omitir cabecera
            
    #         # Obtener el último ID numérico
    #         ultimo_id = 0
    #         for id_str in ids_existentes[1:]:
    #             try:
    #                 num = int(id_str)
    #                 if num > ultimo_id:
    #                     ultimo_id = num
    #             except:
    #                 continue
            
    #         filas_a_añadir = []
            
    #         def formatear_fecha(dt):
    #             return dt.strftime('%d/%m/%Y %H:%M:%S') if dt else ''
            
    #         # Procesar en orden de llegada (fecha_procesamiento)
    #         solicitudes_ordenadas = resultados['aprobados'] + resultados['rechazados']
    #         solicitudes_ordenadas.sort(key=lambda x: x['fecha_procesamiento'])
            
    #         for item in solicitudes_ordenadas:
    #             # Generar nuevo ID incremental
    #             nuevo_id = ultimo_id + 1
    #             ultimo_id = nuevo_id
                
    #             solicitud = item['solicitud']
    #             validacion = item['validacion']
                
    #             # Fecha solicitud: la marca temporal de la hoja de entrada (columna 1)
    #             # Suponemos que en solicitud está el campo con la marca temporal, si no, ajusta aquí
    #             fecha_solicitud_raw = solicitud.get('Marca temporal') or solicitud.get('Timestamp') or solicitud.get('timestamp')
    #             fecha_solicitud_str = ''
    #             if fecha_solicitud_raw:
    #                 try:
    #                     # Intentar parsear y formatear
    #                     if isinstance(fecha_solicitud_raw, str):
    #                         # Ajusta el formato según el que tengas
    #                         if '/' in fecha_solicitud_raw:
    #                             fecha_solicitud = datetime.strptime(fecha_solicitud_raw.split()[0], '%m/%d/%Y')
    #                         else:
    #                             fecha_solicitud = datetime.strptime(fecha_solicitud_raw.split()[0], '%Y-%m-%d')
    #                         fecha_solicitud_str = fecha_solicitud.strftime('%Y-%m-%d')
    #                     elif isinstance(fecha_solicitud_raw, datetime):
    #                         fecha_solicitud_str = fecha_solicitud_raw.strftime('%Y-%m-%d')
    #                 except:
    #                     fecha_solicitud_str = str(fecha_solicitud_raw)
                
    #             fecha_procesamiento_str = formatear_fecha(item['fecha_procesamiento'])
                
    #             estado = 'APROBADO' if item in resultados['aprobados'] else 'RECHAZADO'
    #             # tipo_o_motivo = validacion.get('tipo_usuario', '') if estado == 'APROBADO' else validacion.get('motivo', '')
    #             tipo_o_motivo = validacion.get('motivo', '')
    #             origen = 'Correo'
    #             validacionlima = 'CERRADO' if estado == 'RECHAZADO' else 'PENDIENTE'
    #             fila = [
    #                 str(nuevo_id),
    #                 str(solicitud.get('DNI', '')),
    #                 validacion.get('correo_institucional', '') if estado == 'APROBADO' else str(solicitud.get('Correo institucional a resetear', '')),
    #                 validacion.get('correo_personal', '') if estado == 'APROBADO' else str(solicitud.get('Correo origen', '')),
    #                 fecha_solicitud_str,
    #                 fecha_procesamiento_str,
    #                 estado,
    #                 tipo_o_motivo,
    #                 origen,
    #                 validacionlima
    #             ]
    #             filas_a_añadir.append(fila)
            
    #         if not filas_a_añadir:
    #             print("ℹ️ No hay filas nuevas para añadir a la hoja de salida")
    #             return
            
    #         worksheet_salida.append_rows(filas_a_añadir, value_input_option='USER_ENTERED')
    #         print(f"✅ Se añadieron {len(filas_a_añadir)} filas nuevas a la hoja de salida")
        
    #     except Exception as e:
    #         print(f"❌ Error actualizando hoja de salida: {e}")

    def actualizar_hoja_salida(self, worksheet_salida, resultados):
        try:
            # Nueva cabecera con columnas adicionales
            cabecera_esperada = ['ID', 'DNI', 'Correo Institucional', 'Correo Personal', 'FechaSolicitud', 'Fecha Procesamiento', 'Estado', 'Tipo/Motivo', 'Origen', 'Estado_Lima', 'FechaEnvioLima']
            
            primera_fila = worksheet_salida.row_values(1)
            if not primera_fila or primera_fila[:len(cabecera_esperada)] != cabecera_esperada:
                worksheet_salida.clear()
                worksheet_salida.append_row(cabecera_esperada, value_input_option='USER_ENTERED')
                print("ℹ️ Cabecera actualizada en la hoja de salida")
            
            ultimo_id = self.obtener_ultimo_id(worksheet_salida)
            
            filas_a_añadir = []
            
            def formatear_fecha(dt):
                return dt.strftime('%d/%m/%Y %H:%M:%S') if dt else ''
            
            solicitudes_ordenadas = resultados['aprobados'] + resultados['rechazados']
            solicitudes_ordenadas.sort(key=lambda x: x['fecha_procesamiento'])
            
            for item in solicitudes_ordenadas:
                nuevo_id = ultimo_id + 1
                ultimo_id = nuevo_id
                
                solicitud = item['solicitud']
                validacion = item['validacion']
                
                fecha_solicitud_raw = solicitud.get('Marca temporal') or solicitud.get('Timestamp') or solicitud.get('timestamp')
                fecha_solicitud_str = ''
                if fecha_solicitud_raw:
                    try:
                        if isinstance(fecha_solicitud_raw, str):
                            if '/' in fecha_solicitud_raw:
                                fecha_solicitud = datetime.strptime(fecha_solicitud_raw.split()[0], '%m/%d/%Y')
                            else:
                                fecha_solicitud = datetime.strptime(fecha_solicitud_raw.split()[0], '%Y-%m-%d')
                            fecha_solicitud_str = fecha_solicitud.strftime('%Y-%m-%d')
                        elif isinstance(fecha_solicitud_raw, datetime):
                            fecha_solicitud_str = fecha_solicitud_raw.strftime('%Y-%m-%d')
                    except:
                        fecha_solicitud_str = str(fecha_solicitud_raw)
                
                fecha_procesamiento_str = formatear_fecha(item['fecha_procesamiento'])
                
                estado = 'APROBADO' if item in resultados['aprobados'] else 'RECHAZADO'
                tipo_o_motivo = validacion.get('motivo', '')
                origen = 'Correo'  # O 'Formulario' si lo quieres diferenciar según origen real
                
                # Estado_Lima inicial: 'Pendiente' si aprobado, 'Cerrado' si rechazado
                estado_lima = 'Pendiente' if estado == 'APROBADO' else 'Cerrado'
                
                fecha_envio_lima = ''  # Se puede actualizar luego cuando se envíe a Lima
                
                fila = [
                    str(nuevo_id),
                    str(solicitud.get('DNI', '')),
                    validacion.get('correo_institucional', '') if estado == 'APROBADO' else str(solicitud.get('Correo institucional a resetear', '')),
                    validacion.get('correo_personal', '') if estado == 'APROBADO' else str(solicitud.get('Correo origen', '')),
                    fecha_solicitud_str,
                    fecha_procesamiento_str,
                    estado,
                    tipo_o_motivo,
                    origen,
                    estado_lima,
                    fecha_envio_lima
                ]
                filas_a_añadir.append(fila)
            
            if not filas_a_añadir:
                print("ℹ️ No hay filas nuevas para añadir a la hoja de salida")
                return
            
            worksheet_salida.append_rows(filas_a_añadir, value_input_option='USER_ENTERED')
            print(f"✅ Se añadieron {len(filas_a_añadir)} filas nuevas a la hoja de salida")
        
        except Exception as e:
            print(f"❌ Error actualizando hoja de salida: {e}")

    
    # Generar instrucciones de uso
    # def ejecutar_sistema(self):
    #     print("🚀 SISTEMA DE RESETEO DE CORREO INSTITUCIONAL")
    #     print("Universidad San Martín de Porres")
    #     print("=" * 60)
        
    #     # 1. Conectar a Google Sheets entrada
    #     worksheet_entrada = self.conectar_google_sheets()
    #     if not worksheet_entrada:
    #         return False
        
    #     # 2. Conectar a Google Sheets salida
    #     worksheet_salida = self.conectar_worksheet_salida()
    #     if not worksheet_salida:
    #         print("⚠️ No se pudo conectar a la hoja de salida")
    #         return False
        
    #     # 3. Obtener cantidad de filas en entrada y salida
    #     filas_entrada = self.obtener_cantidad_filas(worksheet_entrada)
    #     filas_salida = self.obtener_cantidad_filas(worksheet_salida)
        
    #     print(f"ℹ️ Filas en entrada: {filas_entrada}, filas en salida: {filas_salida}")
        
    #     if filas_entrada <= filas_salida:
    #         print("ℹ️ No hay nuevas filas para procesar")
    #         return True
        
    #     # 4. Obtener todas las respuestas de la hoja entrada (no solo de hoy)
    #     respuestas = worksheet_entrada.get_all_records()
        
    #     # 5. Filtrar solo las respuestas nuevas (las que están después de filas_salida)
    #     respuestas_nuevas = respuestas[filas_salida:]
    #     print(f"ℹ️ Nuevas respuestas a procesar: {len(respuestas_nuevas)}")
        
    #     if not respuestas_nuevas:
    #         print("ℹ️ No hay respuestas nuevas para procesar")
    #         return True
        
    #     # 6. Procesar solicitudes nuevas
    #     resultados = self.procesar_solicitudes(respuestas_nuevas)
    #     if not resultados:
    #         return False
        
    #     # 7. Actualizar hoja de salida solo con resultados nuevos
    #     self.actualizar_hoja_salida(worksheet_salida, resultados)
        
    #     # 8. Resumen final
    #     print("\n" + "=" * 60)
    #     print("📊 RESUMEN DEL PROCESAMIENTO")
    #     print("=" * 60)
    #     print(f"Total solicitudes procesadas: {len(respuestas_nuevas)}")
    #     print(f"Aprobados: {len(resultados['aprobados'])}")
    #     print(f"Rechazados: {len(resultados['rechazados'])}")
    #     print(f"Errores: {len(resultados['errores'])}")
        
    #     return True



 ####Regresar aca si se rompe xd   
#     def ejecutar_sistema(self):
#         print("🚀 SISTEMA DE RESETEO DE CORREO INSTITUCIONAL")
#         print("Universidad San Martín de Porres")
#         print("=" * 60)
        
#         worksheet_entrada = self.conectar_google_sheets()
#         if not worksheet_entrada:
#             return False
        
#         worksheet_salida = self.conectar_worksheet_salida()
#         if not worksheet_salida:
#             print("⚠️ No se pudo conectar a la hoja de salida")
#             return False
        
#         filas_entrada = self.obtener_cantidad_filas(worksheet_entrada)
#         filas_salida = self.obtener_cantidad_filas(worksheet_salida)
        
#         print(f"ℹ️ Filas en entrada: {filas_entrada}, filas en salida: {filas_salida}")
        
#         if filas_entrada <= filas_salida:
#             print("ℹ️ No hay nuevas filas para procesar")
#             return True
        
#         respuestas = worksheet_entrada.get_all_records()
#         respuestas_nuevas = respuestas[filas_salida:]
#         print(f"ℹ️ Nuevas respuestas a procesar: {len(respuestas_nuevas)}")
        
#         if not respuestas_nuevas:
#             print("ℹ️ No hay respuestas nuevas para procesar")
#             return True
        
#         resultados = self.procesar_solicitudes(respuestas_nuevas, worksheet_salida)
#         if not resultados:
#             return False
        
#         self.actualizar_hoja_salida(worksheet_salida, resultados)
        
#         print("\n" + "=" * 60)
#         print("📊 RESUMEN DEL PROCESAMIENTO")
#         print("=" * 60)
#         print(f"Total solicitudes procesadas: {len(respuestas_nuevas)}")
#         print(f"Aprobados: {len(resultados['aprobados'])}")
#         print(f"Rechazados: {len(resultados['rechazados'])}")
#         print(f"Errores: {len(resultados['errores'])}")
        
#         return True

    
# def main():
#     """Función principal"""
#     sistema = SistemaReseteo()
#     success = sistema.ejecutar_sistema()
    
#     if success:
#         print("\n✅ Sistema ejecutado exitosamente")
#     else:
#         print("\n❌ Error en el sistema")

# if __name__ == "__main__":
#     main() 

    def ejecutar_sistema_por_dni(self, dni):
        print(f"🚀 Procesando solicitud para DNI: {dni}")
        
        worksheet_entrada = self.conectar_google_sheets()
        if not worksheet_entrada:
            return False
        
        worksheet_salida = self.conectar_worksheet_salida()
        if not worksheet_salida:
            print("⚠️ No se pudo conectar a la hoja de salida")
            return False
        
        # Buscar solicitudes en entrada para el DNI
        todas_solicitudes = worksheet_entrada.get_all_records()
        solicitudes_dni = [s for s in todas_solicitudes if str(s.get('DNI', '')).strip() == dni]
        
        if not solicitudes_dni:
            print(f"ℹ️ No se encontraron solicitudes para DNI {dni} en la hoja de entrada")
            return True
        
        # Validar estado Lima actual
        estado_lima = self.obtener_estado_lima_por_dni(worksheet_salida, dni).upper()
        print(f"Estado_Lima actual para DNI {dni}: {estado_lima}")
        
        if estado_lima and estado_lima.lower() not in ['cerrado']:
            mensaje = {
                "correo": f"Tiene una solicitud en proceso con estado {estado_lima} \n \n Respuesta automática, no responder."
            }
            print(json.dumps(mensaje, indent=2))
            # print(f"❌ No se procesa porque Estado_Lima es '{estado_lima}'")
            return True
        
        # Obtener última marca temporal procesada para este DNI
        marca_temporal_salida = self.obtener_marca_temporal_por_dni(worksheet_salida, dni)
        print(f"Marca temporal en hoja salida para DNI {dni}: {marca_temporal_salida}")

        # Procesar la(s) solicitud(es) para ese DNI (puedes decidir si procesar solo la última o todas)
        # Aquí procesamos solo la última solicitud (la más reciente)
        # solicitud = solicitudes_dni[-1]
        
        # Tomar la última solicitud de entrada para el DNI
        solicitud = solicitudes_dni[-1]
        marca_temporal_entrada = solicitud.get('Marca temporal') or solicitud.get('Timestamp') or solicitud.get('timestamp')
        if marca_temporal_entrada:
            marca_temporal_entrada = marca_temporal_entrada.strip()
        
        # Comparar marcas temporales para evitar reprocesar
        if marca_temporal_salida and marca_temporal_entrada == marca_temporal_salida:
            mensaje = {
                "correo": f"Tiene una solicitud recientemente procesada, por favor revise el estado de la solicitud anterior con fecha {marca_temporal_entrada}. \n \n Respuesta automática, no responder."
            }
            print(json.dumps(mensaje, indent=2))
            # print("❌ Solicitud ya procesada anteriormente (misma marca temporal). No se procesa de nuevo.")
            return True
    
        # Procesar solicitud
        connection = self.create_connection()
        if not connection:
            return False
        cursor = connection.cursor()
        
        validacion = self.validar_solicitud(cursor, solicitud)
        cursor.close()
        connection.close()
        
        resultados = {
            'aprobados': [],
            'rechazados': [],
            'errores': []
        }
        
        if validacion['valido']:
            resultados['aprobados'].append({
                'solicitud': solicitud,
                'validacion': validacion,
                'fecha_procesamiento': datetime.now()
            })
            print("✅ Solicitud APROBADA")
        else:
            resultados['rechazados'].append({
                'solicitud': solicitud,
                'validacion': validacion,
                'fecha_procesamiento': datetime.now()
            })
            
            mensaje = {
                "correo": f"Solicitud RECHAZADA: {validacion['motivo']} \n \n Respuesta automática, no responder."
            }
            print(json.dumps(mensaje, indent=2))

            # print(f"❌ Solicitud RECHAZADA: {validacion['motivo']}")
        
        # Actualizar hoja salida con este resultado
        self.actualizar_hoja_salida(worksheet_salida, resultados)
        
        return True

def main():
    if len(sys.argv) < 2:
        print("Uso: python sistema_reseteo_email.py <DNI>")
        sys.exit(1)
    
    dni = sys.argv[1].strip()
    sistema = SistemaReseteo()
    success = sistema.ejecutar_sistema_por_dni(dni)
    
    if success:
        print("\n✅ Proceso finalizado correctamente")
    else:
        print("\n❌ Hubo un error en el proceso")

if __name__ == "__main__":
    main()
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
    
    def buscar_en_mysql(self, cursor, dni):
        """Busca en MySQL usando tu query específico"""
        try:
            # Query para buscar por CODIGOSAP (DNI)
            query = """
                SELECT CODIGOSAP, email 
                FROM email 
                WHERE CODIGOSAP LIKE %s
            """
            
            # Buscar DNI con ceros adelante (formato de tu BD)
            dni_con_ceros = f"%{dni}%"
            
            cursor.execute(query, (dni_con_ceros,))
            resultados = cursor.fetchall()
            
            print(f"🔍 Buscando DNI {dni}: {len(resultados)} registros encontrados")
            
            return resultados
            
        except Exception as e:
            print(f"❌ Error buscando en MySQL: {e}")
            return []


    def buscar_telefonos_en_mysql(self, cursor, dni):
        """Busca teléfonos en MySQL usando CODIGOSAP (DNI)"""
        try:
            query = """
                SELECT NUMERO
                FROM telefono
                WHERE CODIGOSAP LIKE %s
            """
            dni_con_ceros = f"%{dni}%"
            cursor.execute(query, (dni_con_ceros,))
            resultados = cursor.fetchall()
            telefonos = [row[0] for row in resultados if row[0]]
            print(f"🔍 Teléfonos encontrados para DNI {dni}: {telefonos}")
            return telefonos

        except Exception as e:
            print(f"❌ Error buscando teléfonos en MySQL: {e}")
            return []
    
    def validar_solicitud(self, cursor, solicitud):
        """Valida una solicitud contra la base de datos"""
        try:
            # Extraer datos del formulario con los nombres exactos
            # Convertir a string y limpiar espacios
            dni = str(solicitud.get('DNI', '')).strip()
            correo_institucional_form = str(solicitud.get('Correo institucional a resetear', '')).strip()
            correo_personal_form = str(solicitud.get('Correo personal brindado al momento de matricularse', '')).strip()
            telefono_form = str(solicitud.get('Teléfono brindado al momento de matricularse', '')).strip()
            tipousuario_form = str(solicitud.get('Tipo usuario', '')).strip().lower()
            
            print(f"\n🔍 Validando solicitud:")
            print(f"  DNI: {dni}")
            print(f"  Correo institucional: {correo_institucional_form}")
            print(f"  Correo personal: {correo_personal_form}")
            print(f"  Teléfono: {telefono_form}")
            
            if not all([dni, correo_institucional_form, correo_personal_form, telefono_form]):
                return {
                    'valido': False,
                    'motivo': 'Faltan campos obligatorios (DNI, correo institucional, correo personal, telefono)',
                    'datos_bd': None
                }
            
            # Buscar en MySQL
            resultados_mysql = self.buscar_en_mysql(cursor, dni)
            
            if not resultados_mysql:
                return {
                    'valido': False,
                    'motivo': 'DNI no encontrado en la base de datos',
                    'datos_bd': None
                }
            
            # Validar correos
            correos_institucionales = []
            correos_personales = []
            
            for resultado in resultados_mysql:
                email = resultado[1]  # Campo email
                if email:
                    if email.endswith('@usmp.pe'):
                        correos_institucionales.append(email)
                    else:
                        correos_personales.append(email)
            
            print(f"  Correos institucionales encontrados: {correos_institucionales}")
            print(f"  Correos personales encontrados: {correos_personales}")
            
            # Validar correo institucional
            if correo_institucional_form not in correos_institucionales:
                return {
                    'valido': False,
                    'motivo': f'Correo institucional no coincide. Encontrados: {correos_institucionales}',
                    'datos_bd': resultados_mysql
                }
            
            # Validar correo personal
            if correo_personal_form not in correos_personales:
                return {
                    'valido': False,
                    'motivo': f'Correo personal no coincide. Encontrados: {correos_personales}',
                    'datos_bd': resultados_mysql
                }

            
            telefonos_bd = self.buscar_telefonos_en_mysql(cursor, dni)
            if telefono_form not in telefonos_bd:
                return {
                    'valido': False,
                    'motivo': f'Teléfono no coincide. Encontrados: {telefonos_bd}',
                    'datos_bd': resultados_mysql
                }

            # Si llegamos aquí, todo es válido
            return {
                'valido': True,
                'motivo': 'Validación exitosa',
                'datos_bd': resultados_mysql,
                'correo_institucional': correo_institucional_form,
                'correo_personal': correo_personal_form,
                'telefono': telefono_form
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
        
        # 4. Generar reporte
        filename = self.generar_reporte(resultados)
        
        # 5. Resumen final
        print("\n" + "=" * 60)
        print("📊 RESUMEN DEL PROCESAMIENTO")
        print("=" * 60)
        print(f"Total solicitudes: {len(respuestas)}")
        print(f"Aprobados: {len(resultados['aprobados'])}")
        print(f"Rechazados: {len(resultados['rechazados'])}")
        print(f"Errores: {len(resultados['errores'])}")
        if filename:
            print(f"Reporte: {filename}")
        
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
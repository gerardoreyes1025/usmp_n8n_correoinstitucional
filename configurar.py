#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuración del Sistema de Reseteo
Universidad San Martín de Porres
"""

import os
import json

def configurar_sistema():
    """Configura el sistema paso a paso"""
    
    print("🔧 CONFIGURACIÓN DEL SISTEMA DE RESETEO")
    print("Universidad San Martín de Porres")
    print("=" * 50)
    
    config = {}
    
    print("\n📊 PASO 1: CONFIGURACIÓN DE GOOGLE SHEETS")
    print("-" * 40)
    
    config['credentials_file'] = input("Nombre del archivo de credenciales (default: credenciales.json): ") or "credenciales.json"
    config['spreadsheet_name'] = input("Nombre de tu hoja de Google Sheets: ")
    config['worksheet_name'] = input("Nombre de la hoja de trabajo (default: Sheet1): ") or "Sheet1"
    
    print("\n📋 PASO 2: CONFIGURACIÓN DE CAMPOS DEL FORMULARIO")
    print("-" * 40)
    
    print("Nombres exactos de los campos en tu Google Forms:")
    config['campo_dni'] = input("Campo DNI (default: DNI): ") or "DNI"
    config['campo_correo_institucional'] = input("Campo Correo Institucional (default: Correo institucional): ") or "Correo institucional"
    config['campo_correo_personal'] = input("Campo Correo Personal (default: Correo personal): ") or "Correo personal"
    
    # Generar archivo de configuración
    generar_config(config)
    
    # Generar instrucciones
    generar_instrucciones(config)
    
    print("\n" + "=" * 50)
    print("✅ CONFIGURACIÓN COMPLETADA")
    print("=" * 50)
    
    print(f"\n📋 Configuración guardada:")
    print(f"  Archivo credenciales: {config['credentials_file']}")
    print(f"  Hoja de Google Sheets: {config['spreadsheet_name']}")
    print(f"  Campo DNI: {config['campo_dni']}")
    print(f"  Campo Correo Institucional: {config['campo_correo_institucional']}")
    print(f"  Campo Correo Personal: {config['campo_correo_personal']}")
    
    print("\n🔧 Próximos pasos:")
    print("  1. Configura Google Sheets API")
    print("  2. Instala dependencias: pip install -r requirements.txt")
    print("  3. Ejecuta: python sistema_reseteo.py")
    
    return config

def generar_config(config):
    """Genera el archivo de configuración"""
    
    config_content = f'''# Configuración del Sistema de Reseteo
# Universidad San Martín de Porres

# Configuración de Google Sheets
CREDENTIALS_FILE = "{config['credentials_file']}"
SPREADSHEET_NAME = "{config['spreadsheet_name']}"
WORKSHEET_NAME = "{config['worksheet_name']}"

# Configuración de campos del formulario
CAMPOS_FORMULARIO = {{
    'dni': '{config['campo_dni']}',
    'correo_institucional': '{config['campo_correo_institucional']}',
    'correo_personal': '{config['campo_correo_personal']}'
}}

# Configuración MySQL (ya configurada en el script)
MYSQL_CONFIG = {{
    'host': "204.236.249.180",
    'port': 3306,
    'user': "gramos",
    'password': "Iniciousmp2025*",
    'database': "sap"
}}
'''
    
    with open('config.py', 'w', encoding='utf-8') as f:
        f.write(config_content)
    
    print("✅ Archivo config.py creado")

def generar_instrucciones(config):
    """Genera archivo de instrucciones"""
    
    instructions = f'''# INSTRUCCIONES DE CONFIGURACIÓN
## Sistema de Reseteo - Universidad San Martín de Porres

### ✅ Configuración Completada:
- Google Sheets: {config['spreadsheet_name']}
- Campo DNI: {config['campo_dni']}
- Campo Correo Institucional: {config['campo_correo_institucional']}
- Campo Correo Personal: {config['campo_correo_personal']}

### 🔧 PASOS FINALES:

#### 1. Configurar Google Sheets API:
1. Ve a https://console.cloud.google.com/
2. Crea un proyecto nuevo
3. Habilita Google Sheets API
4. Crea credenciales de cuenta de servicio
5. Descarga el archivo JSON
6. Guárdalo como: {config['credentials_file']}

#### 2. Compartir Google Sheets:
1. Abre tu hoja: {config['spreadsheet_name']}
2. Haz clic en "Compartir"
3. Agrega el email de la cuenta de servicio
4. Dale permisos de "Editor"

#### 3. Instalar Dependencias:
```bash
pip install gspread oauth2client mysql-connector-python pandas openpyxl
```

#### 4. Probar el Sistema:
```bash
python sistema_reseteo.py
```

### 📋 Configuración de Google Forms:
Asegúrate de que tu formulario tenga estos campos exactos:
- **{config['campo_dni']}** (texto, obligatorio)
- **{config['campo_correo_institucional']}** (texto, obligatorio)
- **{config['campo_correo_personal']}** (texto, obligatorio)

### 🔍 Cómo funciona:
1. El script lee las respuestas de hoy de tu Google Sheets
2. Para cada solicitud, busca el DNI en la tabla 'email' de MySQL
3. Valida que el correo institucional termine en @usmp.pe
4. Valida que el correo personal coincida con algún correo de la BD
5. Genera un reporte Excel con aprobados/rechazados

### 📊 Reporte Generado:
El reporte incluirá:
- **Hoja "Aprobados"**: Solicitudes válidas
- **Hoja "Rechazados"**: Solicitudes inválidas
- **Hoja "Resumen"**: Estadísticas del día

### ⏰ Programación Automática:
Para ejecutar automáticamente al final del día:

**Windows (Programador de Tareas):**
- Crear tarea para ejecutar: `python sistema_reseteo.py`
- Programar para ejecutar diariamente a las 18:00

**Linux (Cron):**
```bash
crontab -e
# Agregar línea:
0 18 * * * cd /ruta/al/proyecto && python sistema_reseteo.py
```

### 📞 Soporte:
Si tienes problemas:
1. Verifica que el archivo {config['credentials_file']} existe
2. Confirma que tienes acceso a la base de datos MySQL
3. Verifica que los nombres de campos coincidan exactamente
4. Revisa que la hoja de Google Sheets esté compartida correctamente
'''
    
    with open('INSTRUCCIONES.md', 'w', encoding='utf-8') as f:
        f.write(instructions)
    
    print("✅ Archivo INSTRUCCIONES.md creado")

def main():
    """Función principal"""
    try:
        config = configurar_sistema()
        
        print(f"\n🎯 Resumen de configuración:")
        print(f"  Google Sheets: {config['spreadsheet_name']}")
        print(f"  Campo DNI: {config['campo_dni']}")
        print(f"  Campo Correo Institucional: {config['campo_correo_institucional']}")
        print(f"  Campo Correo Personal: {config['campo_correo_personal']}")
        
    except KeyboardInterrupt:
        print("\n\n❌ Configuración cancelada por el usuario")
    except Exception as e:
        print(f"\n❌ Error durante la configuración: {e}")

if __name__ == "__main__":
    main() 
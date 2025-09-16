# Sistema de Reseteo de Correo Institucional
## Universidad San Martín de Porres - Filial

✅ **SISTEMA FUNCIONANDO CORRECTAMENTE**

## 🎯 **Resumen del Sistema**

Este sistema automatiza el proceso de validación de solicitudes de reseteo de contraseñas para correos institucionales de los alumnos.

### **Flujo del Sistema:**
1. **Google Forms** → Los alumnos llenan el formulario
2. **Google Sheets** → Las respuestas se guardan automáticamente
3. **Python Script** → Lee las respuestas y valida contra MySQL
4. **Reporte Excel** → Genera reporte con aprobados/rechazados

## 📁 **Archivos del Sistema**

- **`sistema_reseteo.py`** - Script principal (FUNCIONANDO)
- **`actualizar_campos.py`** - Para cambiar nombres de campos
- **`requirements.txt`** - Dependencias de Python
- **`balmy-cab-467521-j5-55d16655e6c2.json`** - Credenciales Google Sheets

## 🔧 **Configuración Actual**

### **Google Sheets:**
- **Hoja:** Reseteo_correos_usmp
- **Hoja de trabajo:** Respuestas de formulario 1
- **Credenciales:** balmy-cab-467521-j5-55d16655e6c2.json

### **MySQL:**
- **Host:** 204.236.249.180
- **Base de datos:** sap
- **Usuario:** gramos
- **Tabla:** email (con campo CODIGOSAP)

### **Campos del Formulario:**
- **DNI** - Número de DNI del alumno
- **Correo institucional a resetear** - Correo @usmp.pe
- **Correo personal brindado al momento de matricularse** - Correo personal
- **Teléfono brindado al momento de matricularse** - Número de teléfono

## 🚀 **Cómo Usar el Sistema**

### **Ejecución Manual:**
```bash
python sistema_reseteo.py
```

### **Ejecución Automática (Recomendado):**

**Windows - Programador de Tareas:**
1. Abrir "Programador de Tareas"
2. Crear tarea básica
3. Programar para ejecutar diariamente a las 18:00
4. Acción: `python sistema_reseteo.py`

**Linux - Cron:**
```bash
crontab -e
# Agregar línea:
0 18 * * * cd /ruta/al/proyecto && python sistema_reseteo.py
```

## 📊 **Reporte Generado**

El sistema genera un archivo Excel con:
- **Hoja "Aprobados"** - Solicitudes válidas
- **Hoja "Rechazados"** - Solicitudes inválidas con motivo
- **Hoja "Resumen"** - Estadísticas del día

**Formato del archivo:** `reporte_reseteo_YYYY-MM-DD.xlsx`

## 🔍 **Validaciones Realizadas**

1. **DNI:** Busca en tabla `email` usando `CODIGOSAP LIKE '%DNI%'`
2. **Correo Institucional:** Debe terminar en `@usmp.pe` y coincidir con la BD
3. **Correo Personal:** Debe coincidir con algún correo de la BD
4. **Teléfono:** Se incluye en el reporte (validación opcional)

## 🛠️ **Mantenimiento**

### **Cambiar Nombres de Campos:**
Si cambias los campos en Google Forms:
```bash
python actualizar_campos.py
```

### **Instalar Dependencias:**
```bash
pip install -r requirements.txt
```

### **Verificar Conexiones:**
El script muestra automáticamente:
- ✅ Conexión a Google Sheets
- ✅ Conexión a MySQL
- 📊 Número de registros procesados
- 📋 Estadísticas de validación

## 📞 **Soporte**

### **Problemas Comunes:**

1. **Error de Google Sheets:**
   - Verificar que el archivo de credenciales existe
   - Confirmar que la hoja está compartida con la cuenta de servicio

2. **Error de MySQL:**
   - Verificar conexión a internet
   - Confirmar credenciales de base de datos

3. **Campos no encontrados:**
   - Usar `python actualizar_campos.py` para actualizar nombres

### **Logs del Sistema:**
El script muestra información detallada en consola:
- Conexiones exitosas/fallidas
- Número de registros procesados
- Detalles de validación
- Errores específicos

## ✅ **Estado Actual**

- ✅ **Google Sheets API** - Configurado y funcionando
- ✅ **MySQL Connection** - Conectando correctamente
- ✅ **Validaciones** - Funcionando según especificaciones
- ✅ **Reporte Excel** - Generándose correctamente
- ✅ **Campos del Formulario** - Configurados correctamente

## 🎉 **Sistema Listo para Producción**

El sistema está completamente funcional y listo para uso diario. Solo necesitas:

1. **Configurar ejecución automática** (Programador de Tareas o Cron)
2. **Revisar reportes diarios** en la carpeta del proyecto
3. **Enviar reportes a sede central** según procedimientos

---

**Desarrollado para Universidad San Martín de Porres - Filial**
**Fecha de implementación:** Julio 2025 
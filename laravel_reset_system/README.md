# Sistema de Reseteo de Correo Institucional - Laravel
## Universidad San Martín de Porres

## 🎯 **Características del Sistema**

### **Flujo Mejorado:**
1. **Formulario Web** - Interfaz moderna en Laravel
2. **Validación en Tiempo Real** - Verificación instantánea contra MySQL
3. **Código de Verificación** - Envío por email al correo personal
4. **Panel Administrativo** - Gestión completa de solicitudes
5. **API REST** - Para integraciones futuras
6. **Reportes Automáticos** - Generación y envío a sede central

### **Ventajas sobre el sistema Python:**
- ✅ **Interfaz web profesional** - No depende de Google Forms
- ✅ **Validación instantánea** - Feedback inmediato al usuario
- ✅ **Seguridad mejorada** - Códigos de verificación por email
- ✅ **Panel administrativo** - Gestión visual de solicitudes
- ✅ **Base de datos propia** - Control total de los datos
- ✅ **API REST** - Fácil integración con otros sistemas

## 📁 **Estructura del Proyecto**

```
laravel_reset_system/
├── app/
│   ├── Http/
│   │   ├── Controllers/
│   │   │   ├── ResetController.php
│   │   │   ├── AdminController.php
│   │   │   └── ApiController.php
│   │   └── Middleware/
│   ├── Models/
│   │   ├── ResetRequest.php
│   │   ├── VerificationCode.php
│   │   └── Student.php
│   └── Mail/
│       ├── VerificationCodeMail.php
│       └── ResetApprovedMail.php
├── database/
│   ├── migrations/
│   └── seeders/
├── resources/
│   ├── views/
│   │   ├── reset/
│   │   │   ├── form.blade.php
│   │   │   ├── verification.blade.php
│   │   │   └── success.blade.php
│   │   └── admin/
│   │       ├── dashboard.blade.php
│   │       └── requests.blade.php
│   └── js/
├── routes/
│   ├── web.php
│   └── api.php
└── config/
```

## 🔧 **Instalación y Configuración**

### **1. Crear proyecto Laravel:**
```bash
composer create-project laravel/laravel laravel_reset_system
cd laravel_reset_system
```

### **2. Configurar base de datos:**
```env
DB_CONNECTION=mysql
DB_HOST=204.236.249.180
DB_PORT=3306
DB_DATABASE=sap
DB_USERNAME=gramos
DB_PASSWORD=
```

### **3. Configurar email (SMTP):**
```env
MAIL_MAILER=smtp
MAIL_HOST=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=tu_email@gmail.com
MAIL_PASSWORD=tu_contraseña_app
MAIL_ENCRYPTION=tls
MAIL_FROM_ADDRESS=no-reply@usmp.edu.pe
MAIL_FROM_NAME="USMP - Reseteo de Contraseña"
```

### **4. Instalar dependencias:**
```bash
composer install
npm install
```

## 🚀 **Funcionalidades Principales**

### **1. Formulario de Solicitud**
- Interfaz moderna y responsiva
- Validación en tiempo real
- Captcha para seguridad
- Feedback inmediato

### **2. Sistema de Verificación**
- Código de 6 dígitos enviado por email
- Expiración automática (15 minutos)
- Reenvío de códigos
- Verificación segura

### **3. Panel Administrativo**
- Dashboard con estadísticas
- Lista de solicitudes pendientes
- Aprobación/rechazo masivo
- Filtros y búsqueda avanzada

### **4. API REST**
- Endpoints para integraciones
- Autenticación con tokens
- Documentación automática

### **5. Reportes Automáticos**
- Generación diaria de reportes
- Envío automático a sede central
- Múltiples formatos (Excel, PDF)

## 📊 **Base de Datos**

### **Tablas principales:**
- `reset_requests` - Solicitudes de reseteo
- `verification_codes` - Códigos de verificación
- `students` - Cache de datos de estudiantes
- `admin_users` - Usuarios administrativos

### **Relaciones:**
- Una solicitud puede tener múltiples códigos de verificación
- Una solicitud pertenece a un estudiante
- Un estudiante puede tener múltiples solicitudes

## 🔒 **Seguridad**

### **Medidas implementadas:**
- Validación de CSRF en formularios
- Rate limiting para prevenir spam
- Códigos de verificación con expiración
- Logs de auditoría completos
- Sanitización de datos de entrada

### **Validaciones:**
- DNI debe existir en la base de datos
- Correo institucional debe terminar en @usmp.pe
- Correo personal debe coincidir con la BD
- Límite de intentos por día por DNI

## 🎨 **Interfaz de Usuario**

### **Formulario de Solicitud:**
- Diseño moderno y responsivo
- Validación en tiempo real con AJAX
- Mensajes de error claros
- Indicadores de progreso

### **Panel Administrativo:**
- Dashboard con gráficos
- Tabla de solicitudes con paginación
- Filtros avanzados
- Acciones masivas

## 📧 **Sistema de Emails**

### **Tipos de emails:**
1. **Código de Verificación** - Envío del código de 6 dígitos
2. **Solicitud Aprobada** - Confirmación de aprobación
3. **Solicitud Rechazada** - Notificación de rechazo con motivo
4. **Reporte Diario** - Envío a sede central

### **Plantillas:**
- Diseño profesional con logo institucional
- Responsive para móviles
- Versión texto plano incluida

## 🔄 **Flujo Completo**

### **Para el Alumno:**
1. Accede al formulario web
2. Ingresa DNI, correos y teléfono
3. Recibe validación instantánea
4. Recibe código de verificación por email
5. Ingresa el código para confirmar
6. Recibe confirmación de solicitud

### **Para el Administrador:**
1. Accede al panel administrativo
2. Ve solicitudes pendientes
3. Revisa validaciones automáticas
4. Aprueba o rechaza solicitudes
5. Genera reportes
6. Envía notificaciones

## 📈 **Reportes y Analytics**

### **Dashboard:**
- Solicitudes por día/semana/mes
- Tasa de aprobación/rechazo
- Tiempo promedio de procesamiento
- Errores más comunes

### **Reportes:**
- Reporte diario automático
- Reporte semanal de tendencias
- Reporte mensual completo
- Exportación a Excel/PDF

## 🚀 **Despliegue**

### **Requisitos del servidor:**
- PHP 8.1+
- MySQL 5.7+
- Composer
- Node.js (para compilar assets)

### **Configuración de producción:**
```bash
# Optimizar para producción
php artisan config:cache
php artisan route:cache
php artisan view:cache
npm run build
```

### **Tareas programadas:**
```bash
# Agregar al crontab
* * * * * cd /path/to/project && php artisan schedule:run >> /dev/null 2>&1
```

## 🔧 **Mantenimiento**

### **Comandos útiles:**
```bash
# Limpiar códigos expirados
php artisan reset:clean-codes

# Generar reporte manual
php artisan reset:generate-report

# Sincronizar con base de datos externa
php artisan reset:sync-students
```

### **Monitoreo:**
- Logs de Laravel
- Logs de email
- Métricas de rendimiento
- Alertas automáticas

## 📞 **Soporte**

### **Documentación:**
- Guía de instalación
- Manual de usuario
- API documentation
- Troubleshooting

### **Contacto:**
- Email: soporte@usmp.edu.pe
- Teléfono: (01) 513-6300
- Horario: Lunes a Viernes 8:00 AM - 6:00 PM

---

**Desarrollado para Universidad San Martín de Porres**
**Versión:** 1.0.0
**Fecha:** Julio 2025 
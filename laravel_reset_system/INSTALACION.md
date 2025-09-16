# Guía de Instalación - Sistema Laravel de Reseteo
## Universidad San Martín de Porres

## 🚀 **Instalación Paso a Paso**

### **Requisitos Previos:**
- PHP 8.1 o superior
- Composer
- MySQL 5.7 o superior
- Node.js y npm
- Servidor web (Apache/Nginx)

### **Paso 1: Crear Proyecto Laravel**
```bash
# Crear nuevo proyecto Laravel
composer create-project laravel/laravel laravel_reset_system
cd laravel_reset_system

# Instalar dependencias
composer install
npm install
```

### **Paso 2: Configurar Variables de Entorno**
```bash
# Copiar archivo de configuración
cp .env.example .env

# Generar clave de aplicación
php artisan key:generate
```

Editar `.env` con tu configuración:
```env
# Configuración de la aplicación
APP_NAME="Sistema de Reseteo USMP"
APP_ENV=production
APP_DEBUG=false
APP_URL=https://tu-dominio.com

# Base de datos principal (Laravel)
DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=reset_system
DB_USERNAME=tu_usuario
DB_PASSWORD=tu_contraseña

# Base de datos externa (para validación)
EXTERNAL_DB_HOST=204.236.249.180
EXTERNAL_DB_PORT=3306
EXTERNAL_DB_DATABASE=sap
EXTERNAL_DB_USERNAME=gramos
EXTERNAL_DB_PASSWORD=

# Configuración de email
MAIL_MAILER=smtp
MAIL_HOST=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=tu_email@gmail.com
MAIL_PASSWORD=tu_contraseña_app
MAIL_ENCRYPTION=tls
MAIL_FROM_ADDRESS=no-reply@usmp.edu.pe
MAIL_FROM_NAME="USMP - Reseteo de Contraseña"

# Google reCAPTCHA
RECAPTCHA_SITE_KEY=tu_site_key
RECAPTCHA_SECRET_KEY=tu_secret_key
```

### **Paso 3: Crear Base de Datos**
```sql
-- Crear base de datos para el sistema
CREATE DATABASE reset_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### **Paso 4: Ejecutar Migraciones**
```bash
# Ejecutar migraciones
php artisan migrate

# Si necesitas datos de prueba
php artisan db:seed
```

### **Paso 5: Configurar Google reCAPTCHA**
1. Ve a https://www.google.com/recaptcha/admin
2. Crea un nuevo sitio
3. Selecciona reCAPTCHA v2
4. Agrega tu dominio
5. Copia las claves a tu archivo `.env`

### **Paso 6: Configurar Email**
Para Gmail:
1. Activa la verificación en dos pasos
2. Genera una contraseña de aplicación
3. Usa esa contraseña en `MAIL_PASSWORD`

### **Paso 7: Compilar Assets**
```bash
# Compilar assets para producción
npm run build
```

### **Paso 8: Configurar Permisos**
```bash
# Configurar permisos de directorios
chmod -R 775 storage bootstrap/cache
chown -R www-data:www-data storage bootstrap/cache
```

### **Paso 9: Configurar Tareas Programadas**
```bash
# Editar crontab
crontab -e

# Agregar línea para Laravel Scheduler
* * * * * cd /ruta/al/proyecto && php artisan schedule:run >> /dev/null 2>&1
```

### **Paso 10: Configurar Servidor Web**

#### **Apache (.htaccess ya incluido)**
```apache
<VirtualHost *:80>
    ServerName tu-dominio.com
    DocumentRoot /ruta/al/proyecto/public
    
    <Directory /ruta/al/proyecto/public>
        AllowOverride All
        Require all granted
    </Directory>
    
    ErrorLog ${APACHE_LOG_DIR}/reset_system_error.log
    CustomLog ${APACHE_LOG_DIR}/reset_system_access.log combined
</VirtualHost>
```

#### **Nginx**
```nginx
server {
    listen 80;
    server_name tu-dominio.com;
    root /ruta/al/proyecto/public;
    index index.php;

    location / {
        try_files $uri $uri/ /index.php?$query_string;
    }

    location ~ \.php$ {
        fastcgi_pass unix:/var/run/php/php8.1-fpm.sock;
        fastcgi_index index.php;
        fastcgi_param SCRIPT_FILENAME $realpath_root$fastcgi_script_name;
        include fastcgi_params;
    }

    location ~ /\.(?!well-known).* {
        deny all;
    }
}
```

## 🔧 **Configuración Adicional**

### **Crear Usuario Administrador**
```bash
# Crear comando personalizado
php artisan make:command CreateAdminUser

# Ejecutar comando
php artisan create:admin
```

### **Configurar Logs**
```bash
# Crear directorio de logs
mkdir -p storage/logs
chmod 775 storage/logs

# Configurar rotación de logs
sudo nano /etc/logrotate.d/laravel-reset-system
```

### **Configurar Backup**
```bash
# Instalar paquete de backup
composer require spatie/laravel-backup

# Publicar configuración
php artisan vendor:publish --provider="Spatie\Backup\BackupServiceProvider"

# Configurar backup automático
# Editar config/backup.php
```

## 🚀 **Verificación de Instalación**

### **Paso 1: Verificar Conexiones**
```bash
# Verificar conexión a base de datos principal
php artisan tinker
>>> DB::connection()->getPdo();
>>> exit

# Verificar conexión a base de datos externa
php artisan tinker
>>> DB::connection('external_mysql')->getPdo();
>>> exit
```

### **Paso 2: Verificar Email**
```bash
# Probar envío de email
php artisan tinker
>>> Mail::raw('Test email', function($message) { $message->to('test@example.com')->subject('Test'); });
>>> exit
```

### **Paso 3: Verificar reCAPTCHA**
```bash
# Verificar configuración
php artisan config:cache
php artisan route:cache
```

### **Paso 4: Probar Sistema**
1. Visita `https://tu-dominio.com`
2. Deberías ver el formulario de reseteo
3. Prueba con datos válidos
4. Verifica que llegue el código por email

## 📊 **Monitoreo y Mantenimiento**

### **Comandos Útiles**
```bash
# Limpiar caché
php artisan cache:clear
php artisan config:clear
php artisan route:clear
php artisan view:clear

# Optimizar para producción
php artisan config:cache
php artisan route:cache
php artisan view:cache

# Verificar estado del sistema
php artisan about

# Limpiar códigos expirados
php artisan reset:clean-codes

# Generar reporte manual
php artisan reset:generate-report
```

### **Logs Importantes**
```bash
# Ver logs de la aplicación
tail -f storage/logs/laravel.log

# Ver logs de email
tail -f storage/logs/laravel-*.log

# Ver logs del servidor web
tail -f /var/log/apache2/error.log
# o
tail -f /var/log/nginx/error.log
```

### **Backup Automático**
```bash
# Configurar backup diario
php artisan schedule:list

# Ejecutar backup manual
php artisan backup:run
```

## 🔒 **Seguridad**

### **Configuraciones Recomendadas**
```env
# En .env
APP_ENV=production
APP_DEBUG=false
LOG_LEVEL=error
SESSION_SECURE_COOKIE=true
SESSION_SAME_SITE=strict
```

### **Firewall**
```bash
# Configurar UFW
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable
```

### **SSL/HTTPS**
```bash
# Instalar Certbot
sudo apt install certbot python3-certbot-apache

# Obtener certificado SSL
sudo certbot --apache -d tu-dominio.com
```

## 📞 **Soporte**

### **Problemas Comunes**

1. **Error de conexión a base de datos:**
   - Verificar credenciales en `.env`
   - Verificar que MySQL esté ejecutándose
   - Verificar permisos de usuario

2. **Error de email:**
   - Verificar configuración SMTP
   - Verificar contraseña de aplicación
   - Revisar logs de email

3. **Error de reCAPTCHA:**
   - Verificar claves en `.env`
   - Verificar dominio en Google reCAPTCHA
   - Limpiar caché de configuración

4. **Error de permisos:**
   - Verificar permisos de directorios
   - Verificar usuario del servidor web
   - Ejecutar `chmod` y `chown`

### **Contacto**
- Email: soporte@usmp.edu.pe
- Teléfono: (01) 513-6300
- Horario: Lunes a Viernes 8:00 AM - 6:00 PM

---

**Sistema desarrollado para Universidad San Martín de Porres**
**Versión:** 1.0.0
**Fecha:** Julio 2025 
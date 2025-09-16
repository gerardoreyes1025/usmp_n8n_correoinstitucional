#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Actualizador de Campos del Formulario
Universidad San Martín de Porres
"""

def actualizar_campos():
    """Actualiza los nombres de los campos del formulario"""
    
    print("🔧 ACTUALIZADOR DE CAMPOS DEL FORMULARIO")
    print("Universidad San Martín de Porres")
    print("=" * 50)
    
    print("\n📋 Campos actuales del formulario:")
    print("  - DNI")
    print("  - Correo institucional a resetear")
    print("  - Correo personal brindado al momento de matricularse")
    print("  - Teléfono brindado al momento de matricularse")
    
    print("\n¿Quieres actualizar algún campo? (s/n): ")
    respuesta = input().lower()
    
    if respuesta != 's':
        print("✅ No se realizaron cambios")
        return
    
    # Campos actuales
    campos = {
        'dni': 'DNI',
        'correo_institucional': 'Correo institucional a resetear',
        'correo_personal': 'Correo personal brindado al momento de matricularse',
        'telefono': 'Teléfono brindado al momento de matricularse'
    }
    
    print("\n📝 Actualizar campos (presiona Enter para mantener el actual):")
    
    nuevo_dni = input(f"Campo DNI (actual: {campos['dni']}): ").strip()
    if nuevo_dni:
        campos['dni'] = nuevo_dni
    
    nuevo_correo_inst = input(f"Campo Correo Institucional (actual: {campos['correo_institucional']}): ").strip()
    if nuevo_correo_inst:
        campos['correo_institucional'] = nuevo_correo_inst
    
    nuevo_correo_pers = input(f"Campo Correo Personal (actual: {campos['correo_personal']}): ").strip()
    if nuevo_correo_pers:
        campos['correo_personal'] = nuevo_correo_pers
    
    nuevo_telefono = input(f"Campo Teléfono (actual: {campos['telefono']}): ").strip()
    if nuevo_telefono:
        campos['telefono'] = nuevo_telefono
    
    # Generar código actualizado
    generar_codigo_actualizado(campos)
    
    print("\n✅ Campos actualizados exitosamente")
    print("📋 Nuevos campos:")
    for key, value in campos.items():
        print(f"  - {key}: {value}")

def generar_codigo_actualizado(campos):
    """Genera el código actualizado con los nuevos nombres de campos"""
    
    # Leer el archivo actual
    with open('sistema_reseteo.py', 'r', encoding='utf-8') as f:
        contenido = f.read()
    
    # Reemplazar los nombres de campos
    contenido = contenido.replace(
        "'Correo institucional a resetear'",
        f"'{campos['correo_institucional']}'"
    )
    contenido = contenido.replace(
        "'Correo personal brindado al momento de matricularse'",
        f"'{campos['correo_personal']}'"
    )
    contenido = contenido.replace(
        "'Teléfono brindado al momento de matricularse'",
        f"'{campos['telefono']}'"
    )
    
    # Guardar el archivo actualizado
    with open('sistema_reseteo.py', 'w', encoding='utf-8') as f:
        f.write(contenido)
    
    print("✅ Archivo sistema_reseteo.py actualizado")

def mostrar_ayuda():
    """Muestra información de ayuda"""
    print("""
📖 AYUDA - ACTUALIZADOR DE CAMPOS

Este script te permite actualizar fácilmente los nombres de los campos
del formulario de Google Forms en el sistema de reseteo.

🔧 Cómo usar:
1. Ejecuta: python actualizar_campos.py
2. Responde 's' si quieres cambiar algún campo
3. Ingresa el nuevo nombre del campo o presiona Enter para mantener el actual
4. El script actualizará automáticamente el archivo sistema_reseteo.py

📋 Campos disponibles:
- DNI: Campo que contiene el número de DNI del alumno
- Correo Institucional: Campo que contiene el correo @usmp.pe
- Correo Personal: Campo que contiene el correo personal del alumno
- Teléfono: Campo que contiene el número de teléfono

⚠️ Importante:
- Los nombres deben coincidir exactamente con los campos de tu Google Forms
- Si cambias un campo, asegúrate de que el nuevo nombre sea correcto
- Siempre puedes volver a ejecutar este script para corregir errores
    """)

def main():
    """Función principal"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] in ['--help', '-h', 'help']:
        mostrar_ayuda()
        return
    
    try:
        actualizar_campos()
    except KeyboardInterrupt:
        print("\n\n❌ Actualización cancelada por el usuario")
    except Exception as e:
        print(f"\n❌ Error durante la actualización: {e}")

if __name__ == "__main__":
    main() 
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reseteo de Contraseña - Universidad San Martín de Porres</title>
    
    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <!-- Font Awesome -->
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <!-- Google reCAPTCHA -->
    <script src="https://www.google.com/recaptcha/api.js" async defer></script>
    
    <style>
        body {
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            min-height: 100vh;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        .form-container {
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .form-header {
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            color: white;
            padding: 2rem;
            text-align: center;
        }
        
        .form-body {
            padding: 2rem;
        }
        
        .form-control:focus {
            border-color: #3b82f6;
            box-shadow: 0 0 0 0.2rem rgba(59, 130, 246, 0.25);
        }
        
        .btn-primary {
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            border: none;
            padding: 12px 30px;
            font-weight: 600;
        }
        
        .btn-primary:hover {
            background: linear-gradient(135deg, #1e40af 0%, #2563eb 100%);
            transform: translateY(-2px);
        }
        
        .validation-feedback {
            display: none;
            margin-top: 5px;
            font-size: 0.875rem;
        }
        
        .validation-feedback.valid {
            color: #198754;
            display: block;
        }
        
        .validation-feedback.invalid {
            color: #dc3545;
            display: block;
        }
        
        .form-control.is-valid {
            border-color: #198754;
        }
        
        .form-control.is-invalid {
            border-color: #dc3545;
        }
        
        .loading {
            display: none;
        }
        
        .alert {
            border-radius: 10px;
            border: none;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="row justify-content-center align-items-center min-vh-100">
            <div class="col-md-8 col-lg-6">
                <div class="form-container">
                    <div class="form-header">
                        <h2><i class="fas fa-university me-2"></i>USMP</h2>
                        <h4>Reseteo de Contraseña</h4>
                        <p class="mb-0">Universidad San Martín de Porres</p>
                    </div>
                    
                    <div class="form-body">
                        @if(session('error'))
                            <div class="alert alert-danger">
                                <i class="fas fa-exclamation-triangle me-2"></i>
                                {{ session('error') }}
                            </div>
                        @endif
                        
                        @if(session('success'))
                            <div class="alert alert-success">
                                <i class="fas fa-check-circle me-2"></i>
                                {{ session('success') }}
                            </div>
                        @endif
                        
                        <form id="resetForm" method="POST" action="{{ route('reset.submit') }}">
                            @csrf
                            
                            <div class="mb-3">
                                <label for="dni" class="form-label">
                                    <i class="fas fa-id-card me-2"></i>DNI
                                </label>
                                <input type="text" 
                                       class="form-control" 
                                       id="dni" 
                                       name="dni" 
                                       value="{{ old('dni') }}"
                                       placeholder="Ingresa tu número de DNI"
                                       required>
                                <div class="validation-feedback" id="dni-feedback"></div>
                            </div>
                            
                            <div class="mb-3">
                                <label for="correo_institucional" class="form-label">
                                    <i class="fas fa-envelope me-2"></i>Correo Institucional
                                </label>
                                <input type="email" 
                                       class="form-control" 
                                       id="correo_institucional" 
                                       name="correo_institucional" 
                                       value="{{ old('correo_institucional') }}"
                                       placeholder="tu.correo@usmp.pe"
                                       required>
                                <div class="validation-feedback" id="correo_institucional-feedback"></div>
                            </div>
                            
                            <div class="mb-3">
                                <label for="correo_personal" class="form-label">
                                    <i class="fas fa-at me-2"></i>Correo Personal
                                </label>
                                <input type="email" 
                                       class="form-control" 
                                       id="correo_personal" 
                                       name="correo_personal" 
                                       value="{{ old('correo_personal') }}"
                                       placeholder="tu.correo@gmail.com"
                                       required>
                                <div class="validation-feedback" id="correo_personal-feedback"></div>
                            </div>
                            
                            <div class="mb-3">
                                <label for="telefono" class="form-label">
                                    <i class="fas fa-phone me-2"></i>Teléfono (Opcional)
                                </label>
                                <input type="tel" 
                                       class="form-control" 
                                       id="telefono" 
                                       name="telefono" 
                                       value="{{ old('telefono') }}"
                                       placeholder="999 999 999">
                            </div>
                            
                            <div class="mb-3">
                                <div class="g-recaptcha" data-sitekey="{{ config('services.recaptcha.site_key') }}"></div>
                            </div>
                            
                            <div class="d-grid">
                                <button type="submit" class="btn btn-primary" id="submitBtn">
                                    <span class="loading">
                                        <i class="fas fa-spinner fa-spin me-2"></i>Procesando...
                                    </span>
                                    <span class="normal">
                                        <i class="fas fa-paper-plane me-2"></i>Enviar Solicitud
                                    </span>
                                </button>
                            </div>
                        </form>
                        
                        <div class="text-center mt-3">
                            <small class="text-muted">
                                <i class="fas fa-shield-alt me-1"></i>
                                Tus datos están protegidos y solo serán utilizados para verificar tu identidad.
                            </small>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Bootstrap JS -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <!-- jQuery -->
    <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
    
    <script>
        $(document).ready(function() {
            let validationTimeout;
            
            // Validación en tiempo real del DNI
            $('#dni').on('input', function() {
                clearTimeout(validationTimeout);
                const dni = $(this).val();
                
                if (dni.length >= 8) {
                    validationTimeout = setTimeout(function() {
                        validateDni(dni);
                    }, 500);
                } else {
                    clearValidation('dni');
                }
            });
            
            // Validación en tiempo real del correo institucional
            $('#correo_institucional').on('input', function() {
                clearTimeout(validationTimeout);
                const email = $(this).val();
                const dni = $('#dni').val();
                
                if (email && dni) {
                    validationTimeout = setTimeout(function() {
                        validateInstitutionalEmail(dni, email);
                    }, 500);
                } else {
                    clearValidation('correo_institucional');
                }
            });
            
            // Validación en tiempo real del correo personal
            $('#correo_personal').on('input', function() {
                clearTimeout(validationTimeout);
                const email = $(this).val();
                const dni = $('#dni').val();
                
                if (email && dni) {
                    validationTimeout = setTimeout(function() {
                        validatePersonalEmail(dni, email);
                    }, 500);
                } else {
                    clearValidation('correo_personal');
                }
            });
            
            // Envío del formulario
            $('#resetForm').on('submit', function(e) {
                e.preventDefault();
                
                const submitBtn = $('#submitBtn');
                const loading = submitBtn.find('.loading');
                const normal = submitBtn.find('.normal');
                
                // Mostrar loading
                loading.show();
                normal.hide();
                submitBtn.prop('disabled', true);
                
                $.ajax({
                    url: $(this).attr('action'),
                    method: 'POST',
                    data: $(this).serialize(),
                    success: function(response) {
                        if (response.success) {
                            // Redirigir a verificación
                            window.location.href = '{{ route("reset.verification", "") }}/' + response.request_id;
                        } else {
                            showAlert('danger', response.message);
                        }
                    },
                    error: function(xhr) {
                        if (xhr.status === 422) {
                            const errors = xhr.responseJSON.errors;
                            Object.keys(errors).forEach(function(field) {
                                showFieldError(field, errors[field][0]);
                            });
                        } else if (xhr.responseJSON && xhr.responseJSON.message) {
                            showAlert('danger', xhr.responseJSON.message);
                        } else {
                            showAlert('danger', 'Error al procesar la solicitud. Intenta nuevamente.');
                        }
                    },
                    complete: function() {
                        // Ocultar loading
                        loading.hide();
                        normal.show();
                        submitBtn.prop('disabled', false);
                    }
                });
            });
            
            // Funciones de validación
            function validateDni(dni) {
                $.ajax({
                    url: '{{ route("reset.validate.dni") }}',
                    method: 'POST',
                    data: {
                        dni: dni,
                        _token: '{{ csrf_token() }}'
                    },
                    success: function(response) {
                        if (response.valid) {
                            showFieldSuccess('dni', response.message);
                        } else {
                            showFieldError('dni', response.message);
                        }
                    }
                });
            }
            
            function validateInstitutionalEmail(dni, email) {
                $.ajax({
                    url: '{{ route("reset.validate.institutional-email") }}',
                    method: 'POST',
                    data: {
                        dni: dni,
                        email: email,
                        _token: '{{ csrf_token() }}'
                    },
                    success: function(response) {
                        if (response.valid) {
                            showFieldSuccess('correo_institucional', response.message);
                        } else {
                            showFieldError('correo_institucional', response.message);
                        }
                    }
                });
            }
            
            function validatePersonalEmail(dni, email) {
                $.ajax({
                    url: '{{ route("reset.validate.personal-email") }}',
                    method: 'POST',
                    data: {
                        dni: dni,
                        email: email,
                        _token: '{{ csrf_token() }}'
                    },
                    success: function(response) {
                        if (response.valid) {
                            showFieldSuccess('correo_personal', response.message);
                        } else {
                            showFieldError('correo_personal', response.message);
                        }
                    }
                });
            }
            
            function showFieldSuccess(field, message) {
                $(`#${field}`).removeClass('is-invalid').addClass('is-valid');
                $(`#${field}-feedback`).removeClass('invalid').addClass('valid').text(message);
            }
            
            function showFieldError(field, message) {
                $(`#${field}`).removeClass('is-valid').addClass('is-invalid');
                $(`#${field}-feedback`).removeClass('valid').addClass('invalid').text(message);
            }
            
            function clearValidation(field) {
                $(`#${field}`).removeClass('is-valid is-invalid');
                $(`#${field}-feedback`).removeClass('valid invalid').text('');
            }
            
            function showAlert(type, message) {
                const alertHtml = `
                    <div class="alert alert-${type} alert-dismissible fade show">
                        <i class="fas fa-${type === 'danger' ? 'exclamation-triangle' : 'check-circle'} me-2"></i>
                        ${message}
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                `;
                
                $('.form-body').prepend(alertHtml);
            }
        });
    </script>
</body>
</html> 
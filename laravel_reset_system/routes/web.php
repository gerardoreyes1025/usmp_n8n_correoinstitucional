<?php

use Illuminate\Support\Facades\Route;
use App\Http\Controllers\ResetController;
use App\Http\Controllers\AdminController;

/*
|--------------------------------------------------------------------------
| Web Routes
|--------------------------------------------------------------------------
*/

// Rutas públicas del sistema de reseteo
Route::prefix('reset')->name('reset.')->group(function () {
    // Formulario de solicitud
    Route::get('/', [ResetController::class, 'showForm'])->name('form');
    
    // Procesar solicitud
    Route::post('/submit', [ResetController::class, 'submitRequest'])->name('submit');
    
    // Verificación de código
    Route::get('/verification/{requestId}', [ResetController::class, 'showVerification'])->name('verification');
    Route::post('/verification/{requestId}', [ResetController::class, 'verifyCode'])->name('verify');
    
    // Reenviar código
    Route::post('/resend/{requestId}', [ResetController::class, 'resendCode'])->name('resend');
    
    // Página de éxito
    Route::get('/success/{requestId}', [ResetController::class, 'showSuccess'])->name('success');
    
    // Validaciones AJAX
    Route::post('/validate/dni', [ResetController::class, 'validateDni'])->name('validate.dni');
    Route::post('/validate/institutional-email', [ResetController::class, 'validateInstitutionalEmail'])->name('validate.institutional-email');
    Route::post('/validate/personal-email', [ResetController::class, 'validatePersonalEmail'])->name('validate.personal-email');
});

// Rutas administrativas (protegidas)
Route::prefix('admin')->name('admin.')->middleware(['auth', 'admin'])->group(function () {
    // Dashboard
    Route::get('/', [AdminController::class, 'dashboard'])->name('dashboard');
    
    // Gestión de solicitudes
    Route::get('/requests', [AdminController::class, 'requests'])->name('requests');
    Route::get('/requests/{request}', [AdminController::class, 'showRequest'])->name('requests.show');
    
    // Aprobar/Rechazar solicitudes
    Route::post('/requests/{request}/approve', [AdminController::class, 'approveRequest'])->name('requests.approve');
    Route::post('/requests/{request}/reject', [AdminController::class, 'rejectRequest'])->name('requests.reject');
    
    // Acciones masivas
    Route::post('/requests/bulk-approve', [AdminController::class, 'bulkApprove'])->name('requests.bulk-approve');
    Route::post('/requests/bulk-reject', [AdminController::class, 'bulkReject'])->name('requests.bulk-reject');
    
    // Reportes
    Route::get('/reports', [AdminController::class, 'reports'])->name('reports');
    Route::get('/reports/daily', [AdminController::class, 'dailyReport'])->name('reports.daily');
    Route::get('/reports/weekly', [AdminController::class, 'weeklyReport'])->name('reports.weekly');
    Route::get('/reports/monthly', [AdminController::class, 'monthlyReport'])->name('reports.monthly');
    
    // Exportar reportes
    Route::get('/reports/export/excel', [AdminController::class, 'exportExcel'])->name('reports.excel');
    Route::get('/reports/export/pdf', [AdminController::class, 'exportPdf'])->name('reports.pdf');
    
    // Configuración
    Route::get('/settings', [AdminController::class, 'settings'])->name('settings');
    Route::post('/settings', [AdminController::class, 'updateSettings'])->name('settings.update');
    
    // Estadísticas
    Route::get('/statistics', [AdminController::class, 'statistics'])->name('statistics');
    Route::get('/statistics/api', [AdminController::class, 'statisticsApi'])->name('statistics.api');
});

// Ruta principal redirige al formulario
Route::get('/', function () {
    return redirect()->route('reset.form');
});

// Rutas de autenticación (si usas Laravel Breeze o Jetstream)
require __DIR__.'/auth.php'; 
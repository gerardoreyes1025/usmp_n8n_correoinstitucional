<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\HasMany;

class ResetRequest extends Model
{
    use HasFactory;

    protected $fillable = [
        'dni',
        'correo_institucional',
        'correo_personal',
        'telefono',
        'ip_address',
        'user_agent',
        'status', // pending, verified, approved, rejected
        'verification_attempts',
        'approved_at',
        'rejected_at',
        'rejection_reason',
        'admin_notes'
    ];

    protected $casts = [
        'approved_at' => 'datetime',
        'rejected_at' => 'datetime',
        'verification_attempts' => 'integer',
    ];

    /**
     * Relación con códigos de verificación
     */
    public function verificationCodes(): HasMany
    {
        return $this->hasMany(VerificationCode::class);
    }

    /**
     * Relación con estudiante (cache)
     */
    public function student()
    {
        return $this->belongsTo(Student::class, 'dni', 'dni');
    }

    /**
     * Scope para solicitudes pendientes
     */
    public function scopePending($query)
    {
        return $query->where('status', 'pending');
    }

    /**
     * Scope para solicitudes verificadas
     */
    public function scopeVerified($query)
    {
        return $query->where('status', 'verified');
    }

    /**
     * Scope para solicitudes aprobadas
     */
    public function scopeApproved($query)
    {
        return $query->where('status', 'approved');
    }

    /**
     * Scope para solicitudes rechazadas
     */
    public function scopeRejected($query)
    {
        return $query->where('status', 'rejected');
    }

    /**
     * Scope para solicitudes de hoy
     */
    public function scopeToday($query)
    {
        return $query->whereDate('created_at', today());
    }

    /**
     * Verificar si la solicitud puede ser verificada
     */
    public function canBeVerified(): bool
    {
        return $this->status === 'pending' && $this->verification_attempts < 3;
    }

    /**
     * Verificar si la solicitud puede ser aprobada
     */
    public function canBeApproved(): bool
    {
        return $this->status === 'verified';
    }

    /**
     * Marcar como verificada
     */
    public function markAsVerified(): void
    {
        $this->update(['status' => 'verified']);
    }

    /**
     * Marcar como aprobada
     */
    public function markAsApproved(string $adminNotes = null): void
    {
        $this->update([
            'status' => 'approved',
            'approved_at' => now(),
            'admin_notes' => $adminNotes
        ]);
    }

    /**
     * Marcar como rechazada
     */
    public function markAsRejected(string $reason, string $adminNotes = null): void
    {
        $this->update([
            'status' => 'rejected',
            'rejected_at' => now(),
            'rejection_reason' => $reason,
            'admin_notes' => $adminNotes
        ]);
    }

    /**
     * Incrementar intentos de verificación
     */
    public function incrementVerificationAttempts(): void
    {
        $this->increment('verification_attempts');
    }

    /**
     * Obtener el código de verificación activo
     */
    public function getActiveVerificationCode()
    {
        return $this->verificationCodes()
            ->where('expires_at', '>', now())
            ->where('used', false)
            ->latest()
            ->first();
    }

    /**
     * Verificar si tiene demasiados intentos
     */
    public function hasTooManyAttempts(): bool
    {
        return $this->verification_attempts >= 3;
    }

    /**
     * Obtener estadísticas de solicitudes
     */
    public static function getStatistics()
    {
        return [
            'total' => self::count(),
            'pending' => self::pending()->count(),
            'verified' => self::verified()->count(),
            'approved' => self::approved()->count(),
            'rejected' => self::rejected()->count(),
            'today' => self::today()->count(),
        ];
    }
} 
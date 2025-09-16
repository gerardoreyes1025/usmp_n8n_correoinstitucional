<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Support\Str;

class VerificationCode extends Model
{
    use HasFactory;

    protected $fillable = [
        'reset_request_id',
        'code',
        'expires_at',
        'used',
        'used_at'
    ];

    protected $casts = [
        'expires_at' => 'datetime',
        'used_at' => 'datetime',
        'used' => 'boolean',
    ];

    /**
     * Relación con la solicitud de reseteo
     */
    public function resetRequest(): BelongsTo
    {
        return $this->belongsTo(ResetRequest::class);
    }

    /**
     * Generar un nuevo código de verificación
     */
    public static function generateCode(): string
    {
        return str_pad(random_int(0, 999999), 6, '0', STR_PAD_LEFT);
    }

    /**
     * Crear un nuevo código de verificación para una solicitud
     */
    public static function createForRequest(ResetRequest $request): self
    {
        // Invalidar códigos anteriores
        self::where('reset_request_id', $request->id)
            ->where('used', false)
            ->update(['used' => true, 'used_at' => now()]);

        return self::create([
            'reset_request_id' => $request->id,
            'code' => self::generateCode(),
            'expires_at' => now()->addMinutes(15), // 15 minutos de validez
            'used' => false
        ]);
    }

    /**
     * Verificar si el código es válido
     */
    public function isValid(): bool
    {
        return !$this->used && $this->expires_at->isFuture();
    }

    /**
     * Marcar como usado
     */
    public function markAsUsed(): void
    {
        $this->update([
            'used' => true,
            'used_at' => now()
        ]);
    }

    /**
     * Scope para códigos válidos
     */
    public function scopeValid($query)
    {
        return $query->where('used', false)
                    ->where('expires_at', '>', now());
    }

    /**
     * Scope para códigos expirados
     */
    public function scopeExpired($query)
    {
        return $query->where('expires_at', '<=', now());
    }

    /**
     * Scope para códigos usados
     */
    public function scopeUsed($query)
    {
        return $query->where('used', true);
    }

    /**
     * Limpiar códigos expirados
     */
    public static function cleanExpiredCodes(): int
    {
        return self::expired()->where('used', false)->update([
            'used' => true,
            'used_at' => now()
        ]);
    }

    /**
     * Obtener códigos por solicitud
     */
    public static function getByRequest(int $requestId)
    {
        return self::where('reset_request_id', $requestId)
                  ->orderBy('created_at', 'desc')
                  ->get();
    }

    /**
     * Verificar código para una solicitud
     */
    public static function verifyCode(int $requestId, string $code): bool
    {
        $verificationCode = self::where('reset_request_id', $requestId)
                               ->where('code', $code)
                               ->where('used', false)
                               ->where('expires_at', '>', now())
                               ->first();

        if ($verificationCode) {
            $verificationCode->markAsUsed();
            return true;
        }

        return false;
    }

    /**
     * Obtener estadísticas de códigos
     */
    public static function getStatistics()
    {
        return [
            'total' => self::count(),
            'valid' => self::valid()->count(),
            'expired' => self::expired()->count(),
            'used' => self::used()->count(),
            'today' => self::whereDate('created_at', today())->count(),
        ];
    }
} 
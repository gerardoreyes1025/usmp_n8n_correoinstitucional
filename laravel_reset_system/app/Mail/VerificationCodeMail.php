<?php

namespace App\Mail;

use App\Models\ResetRequest;
use App\Models\VerificationCode;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Mail\Mailable;
use Illuminate\Mail\Mailables\Content;
use Illuminate\Mail\Mailables\Envelope;
use Illuminate\Queue\SerializesModels;

class VerificationCodeMail extends Mailable
{
    use Queueable, SerializesModels;

    public $resetRequest;
    public $verificationCode;
    public $institutionName = 'Universidad San Martín de Porres';

    /**
     * Create a new message instance.
     */
    public function __construct(ResetRequest $resetRequest, VerificationCode $verificationCode)
    {
        $this->resetRequest = $resetRequest;
        $this->verificationCode = $verificationCode;
    }

    /**
     * Get the message envelope.
     */
    public function envelope(): Envelope
    {
        return new Envelope(
            subject: 'Código de Verificación - Reseteo de Contraseña USMP',
            from: config('mail.from.address'),
        );
    }

    /**
     * Get the message content definition.
     */
    public function content(): Content
    {
        return new Content(
            view: 'emails.verification-code',
            with: [
                'resetRequest' => $this->resetRequest,
                'verificationCode' => $this->verificationCode,
                'institutionName' => $this->institutionName,
                'verificationUrl' => route('reset.verification', $this->resetRequest->id),
                'expiresAt' => $this->verificationCode->expires_at->format('H:i'),
            ],
        );
    }

    /**
     * Get the attachments for the message.
     *
     * @return array<int, \Illuminate\Mail\Mailables\Attachment>
     */
    public function attachments(): array
    {
        return [];
    }
} 
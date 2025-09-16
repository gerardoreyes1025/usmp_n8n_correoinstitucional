<?php

namespace App\Http\Controllers;

use App\Models\ResetRequest;
use App\Models\VerificationCode;
use App\Mail\VerificationCodeMail;
use App\Mail\ResetApprovedMail;
use App\Mail\ResetRejectedMail;
use App\Services\StudentValidationService;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Mail;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Validator;

class ResetController extends Controller
{
    protected $studentValidationService;

    public function __construct(StudentValidationService $studentValidationService)
    {
        $this->studentValidationService = $studentValidationService;
    }

    /**
     * Mostrar formulario de solicitud
     */
    public function showForm()
    {
        return view('reset.form');
    }

    /**
     * Procesar solicitud de reseteo
     */
    public function submitRequest(Request $request)
    {
        // Validar datos del formulario
        $validator = Validator::make($request->all(), [
            'dni' => 'required|string|min:8|max:20',
            'correo_institucional' => 'required|email|ends_with:usmp.pe',
            'correo_personal' => 'required|email',
            'telefono' => 'nullable|string|max:20',
            'g-recaptcha-response' => 'required|recaptcha'
        ], [
            'dni.required' => 'El DNI es obligatorio',
            'dni.min' => 'El DNI debe tener al menos 8 caracteres',
            'correo_institucional.required' => 'El correo institucional es obligatorio',
            'correo_institucional.ends_with' => 'El correo institucional debe terminar en @usmp.pe',
            'correo_personal.required' => 'El correo personal es obligatorio',
            'correo_personal.email' => 'El correo personal debe ser válido',
            'g-recaptcha-response.required' => 'Por favor completa el captcha'
        ]);

        if ($validator->fails()) {
            return response()->json([
                'success' => false,
                'errors' => $validator->errors()
            ], 422);
        }

        try {
            DB::beginTransaction();

            // Verificar límite de intentos diarios
            $dailyAttempts = ResetRequest::where('dni', $request->dni)
                ->whereDate('created_at', today())
                ->count();

            if ($dailyAttempts >= 3) {
                return response()->json([
                    'success' => false,
                    'message' => 'Has excedido el límite de 3 intentos por día. Intenta mañana.'
                ], 429);
            }

            // Validar datos contra la base de datos externa
            $validationResult = $this->studentValidationService->validateStudent(
                $request->dni,
                $request->correo_institucional,
                $request->correo_personal,
                $request->telefono
            );

            if (!$validationResult['valid']) {
                return response()->json([
                    'success' => false,
                    'message' => $validationResult['message']
                ], 422);
            }

            // Crear solicitud de reseteo
            $resetRequest = ResetRequest::create([
                'dni' => $request->dni,
                'correo_institucional' => $request->correo_institucional,
                'correo_personal' => $request->correo_personal,
                'telefono' => $request->telefono,
                'ip_address' => $request->ip(),
                'user_agent' => $request->userAgent(),
                'status' => 'pending',
                'verification_attempts' => 0
            ]);

            // Generar código de verificación
            $verificationCode = VerificationCode::createForRequest($resetRequest);

            // Enviar código por email
            Mail::to($request->correo_personal)
                ->send(new VerificationCodeMail($resetRequest, $verificationCode));

            DB::commit();

            Log::info('Solicitud de reseteo creada', [
                'dni' => $request->dni,
                'request_id' => $resetRequest->id
            ]);

            return response()->json([
                'success' => true,
                'message' => 'Solicitud enviada. Revisa tu correo personal para el código de verificación.',
                'request_id' => $resetRequest->id
            ]);

        } catch (\Exception $e) {
            DB::rollBack();
            Log::error('Error al crear solicitud de reseteo', [
                'error' => $e->getMessage(),
                'dni' => $request->dni
            ]);

            return response()->json([
                'success' => false,
                'message' => 'Error al procesar la solicitud. Intenta nuevamente.'
            ], 500);
        }
    }

    /**
     * Mostrar formulario de verificación
     */
    public function showVerification($requestId)
    {
        $resetRequest = ResetRequest::findOrFail($requestId);

        if ($resetRequest->status !== 'pending') {
            return redirect()->route('reset.form')
                ->with('error', 'Esta solicitud ya no está pendiente de verificación.');
        }

        return view('reset.verification', compact('resetRequest'));
    }

    /**
     * Verificar código
     */
    public function verifyCode(Request $request, $requestId)
    {
        $validator = Validator::make($request->all(), [
            'code' => 'required|string|size:6'
        ]);

        if ($validator->fails()) {
            return response()->json([
                'success' => false,
                'errors' => $validator->errors()
            ], 422);
        }

        $resetRequest = ResetRequest::findOrFail($requestId);

        if ($resetRequest->status !== 'pending') {
            return response()->json([
                'success' => false,
                'message' => 'Esta solicitud ya no está pendiente de verificación.'
            ], 422);
        }

        if ($resetRequest->hasTooManyAttempts()) {
            return response()->json([
                'success' => false,
                'message' => 'Has excedido el número máximo de intentos. Contacta soporte.'
            ], 429);
        }

        // Verificar código
        if (VerificationCode::verifyCode($requestId, $request->code)) {
            $resetRequest->markAsVerified();
            
            Log::info('Código verificado exitosamente', [
                'request_id' => $requestId,
                'dni' => $resetRequest->dni
            ]);

            return response()->json([
                'success' => true,
                'message' => 'Código verificado correctamente. Tu solicitud será revisada por el administrador.',
                'redirect' => route('reset.success', $requestId)
            ]);
        } else {
            $resetRequest->incrementVerificationAttempts();

            return response()->json([
                'success' => false,
                'message' => 'Código inválido o expirado. Intenta nuevamente.'
            ], 422);
        }
    }

    /**
     * Reenviar código de verificación
     */
    public function resendCode($requestId)
    {
        $resetRequest = ResetRequest::findOrFail($requestId);

        if ($resetRequest->status !== 'pending') {
            return response()->json([
                'success' => false,
                'message' => 'Esta solicitud ya no está pendiente de verificación.'
            ], 422);
        }

        try {
            // Generar nuevo código
            $verificationCode = VerificationCode::createForRequest($resetRequest);

            // Enviar nuevo código por email
            Mail::to($resetRequest->correo_personal)
                ->send(new VerificationCodeMail($resetRequest, $verificationCode));

            Log::info('Código reenviado', [
                'request_id' => $requestId,
                'dni' => $resetRequest->dni
            ]);

            return response()->json([
                'success' => true,
                'message' => 'Nuevo código enviado a tu correo personal.'
            ]);

        } catch (\Exception $e) {
            Log::error('Error al reenviar código', [
                'error' => $e->getMessage(),
                'request_id' => $requestId
            ]);

            return response()->json([
                'success' => false,
                'message' => 'Error al reenviar el código. Intenta nuevamente.'
            ], 500);
        }
    }

    /**
     * Mostrar página de éxito
     */
    public function showSuccess($requestId)
    {
        $resetRequest = ResetRequest::findOrFail($requestId);

        if ($resetRequest->status !== 'verified') {
            return redirect()->route('reset.form')
                ->with('error', 'Acceso no autorizado.');
        }

        return view('reset.success', compact('resetRequest'));
    }

    /**
     * Validar DNI en tiempo real (AJAX)
     */
    public function validateDni(Request $request)
    {
        $dni = $request->input('dni');

        if (empty($dni)) {
            return response()->json([
                'valid' => false,
                'message' => 'DNI es obligatorio'
            ]);
        }

        $result = $this->studentValidationService->validateDni($dni);

        return response()->json($result);
    }

    /**
     * Validar correo institucional en tiempo real (AJAX)
     */
    public function validateInstitutionalEmail(Request $request)
    {
        $email = $request->input('email');
        $dni = $request->input('dni');

        if (empty($email)) {
            return response()->json([
                'valid' => false,
                'message' => 'Correo institucional es obligatorio'
            ]);
        }

        if (!str_ends_with($email, '@usmp.pe')) {
            return response()->json([
                'valid' => false,
                'message' => 'El correo debe terminar en @usmp.pe'
            ]);
        }

        $result = $this->studentValidationService->validateInstitutionalEmail($dni, $email);

        return response()->json($result);
    }

    /**
     * Validar correo personal en tiempo real (AJAX)
     */
    public function validatePersonalEmail(Request $request)
    {
        $email = $request->input('email');
        $dni = $request->input('dni');

        if (empty($email)) {
            return response()->json([
                'valid' => false,
                'message' => 'Correo personal es obligatorio'
            ]);
        }

        $result = $this->studentValidationService->validatePersonalEmail($dni, $email);

        return response()->json($result);
    }
} 
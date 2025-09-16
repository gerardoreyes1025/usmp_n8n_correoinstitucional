<?php

namespace App\Services;

use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;

class StudentValidationService
{
    /**
     * Configuración de la base de datos externa
     */
    protected $externalDbConfig = [
        'host' => '204.236.249.180',
        'port' => 3306,
        'database' => 'sap',
        'username' => 'gramos',
        'password' => ''
    ];

    /**
     * Validar estudiante completo
     */
    public function validateStudent(string $dni, string $correoInstitucional, string $correoPersonal, ?string $telefono = null): array
    {
        try {
            // Conectar a la base de datos externa
            $externalDb = $this->connectToExternalDb();

            // Buscar estudiante por DNI
            $student = $this->findStudentByDni($externalDb, $dni);

            if (!$student) {
                return [
                    'valid' => false,
                    'message' => 'DNI no encontrado en nuestros registros.'
                ];
            }

            // Validar correo institucional
            if (!$this->validateInstitutionalEmailFromDb($student, $correoInstitucional)) {
                return [
                    'valid' => false,
                    'message' => 'El correo institucional no coincide con nuestros registros.'
                ];
            }

            // Validar correo personal
            if (!$this->validatePersonalEmailFromDb($student, $correoPersonal)) {
                return [
                    'valid' => false,
                    'message' => 'El correo personal no coincide con nuestros registros.'
                ];
            }

            // Validar teléfono (opcional)
            if ($telefono && !$this->validatePhoneFromDb($student, $telefono)) {
                return [
                    'valid' => false,
                    'message' => 'El teléfono no coincide con nuestros registros.'
                ];
            }

            return [
                'valid' => true,
                'message' => 'Datos validados correctamente.',
                'student_data' => $student
            ];

        } catch (\Exception $e) {
            Log::error('Error validando estudiante', [
                'dni' => $dni,
                'error' => $e->getMessage()
            ]);

            return [
                'valid' => false,
                'message' => 'Error al validar datos. Intenta nuevamente.'
            ];
        }
    }

    /**
     * Validar solo DNI
     */
    public function validateDni(string $dni): array
    {
        try {
            $externalDb = $this->connectToExternalDb();
            $student = $this->findStudentByDni($externalDb, $dni);

            if ($student) {
                return [
                    'valid' => true,
                    'message' => 'DNI válido.'
                ];
            }

            return [
                'valid' => false,
                'message' => 'DNI no encontrado en nuestros registros.'
            ];

        } catch (\Exception $e) {
            Log::error('Error validando DNI', [
                'dni' => $dni,
                'error' => $e->getMessage()
            ]);

            return [
                'valid' => false,
                'message' => 'Error al validar DNI.'
            ];
        }
    }

    /**
     * Validar correo institucional
     */
    public function validateInstitutionalEmail(string $dni, string $email): array
    {
        try {
            $externalDb = $this->connectToExternalDb();
            $student = $this->findStudentByDni($externalDb, $dni);

            if (!$student) {
                return [
                    'valid' => false,
                    'message' => 'DNI no encontrado.'
                ];
            }

            if ($this->validateInstitutionalEmailFromDb($student, $email)) {
                return [
                    'valid' => true,
                    'message' => 'Correo institucional válido.'
                ];
            }

            return [
                'valid' => false,
                'message' => 'El correo institucional no coincide con nuestros registros.'
            ];

        } catch (\Exception $e) {
            Log::error('Error validando correo institucional', [
                'dni' => $dni,
                'email' => $email,
                'error' => $e->getMessage()
            ]);

            return [
                'valid' => false,
                'message' => 'Error al validar correo institucional.'
            ];
        }
    }

    /**
     * Validar correo personal
     */
    public function validatePersonalEmail(string $dni, string $email): array
    {
        try {
            $externalDb = $this->connectToExternalDb();
            $student = $this->findStudentByDni($externalDb, $dni);

            if (!$student) {
                return [
                    'valid' => false,
                    'message' => 'DNI no encontrado.'
                ];
            }

            if ($this->validatePersonalEmailFromDb($student, $email)) {
                return [
                    'valid' => true,
                    'message' => 'Correo personal válido.'
                ];
            }

            return [
                'valid' => false,
                'message' => 'El correo personal no coincide con nuestros registros.'
            ];

        } catch (\Exception $e) {
            Log::error('Error validando correo personal', [
                'dni' => $dni,
                'email' => $email,
                'error' => $e->getMessage()
            ]);

            return [
                'valid' => false,
                'message' => 'Error al validar correo personal.'
            ];
        }
    }

    /**
     * Conectar a la base de datos externa
     */
    protected function connectToExternalDb()
    {
        return DB::connection('external_mysql');
    }

    /**
     * Buscar estudiante por DNI
     */
    protected function findStudentByDni($connection, string $dni): ?object
    {
        $query = "
            SELECT CODIGOSAP, email 
            FROM email 
            WHERE CODIGOSAP LIKE ?
        ";

        $result = $connection->select($query, ["%{$dni}%"]);

        return !empty($result) ? $result[0] : null;
    }

    /**
     * Validar correo institucional desde la base de datos
     */
    protected function validateInstitutionalEmailFromDb(object $student, string $email): bool
    {
        // Verificar que el email termine en @usmp.pe
        if (!str_ends_with($email, '@usmp.pe')) {
            return false;
        }

        // Verificar que el email esté en los registros del estudiante
        $studentEmails = $this->getStudentEmails($student);
        
        return in_array($email, $studentEmails);
    }

    /**
     * Validar correo personal desde la base de datos
     */
    protected function validatePersonalEmailFromDb(object $student, string $email): bool
    {
        $studentEmails = $this->getStudentEmails($student);
        
        return in_array($email, $studentEmails);
    }

    /**
     * Validar teléfono desde la base de datos
     */
    protected function validatePhoneFromDb(object $student, string $phone): bool
    {
        // Por ahora, omitimos la validación de teléfono
        // ya que mencionaste que hay problemas en la BD
        return true;
    }

    /**
     * Obtener todos los emails del estudiante
     */
    protected function getStudentEmails(object $student): array
    {
        $emails = [];
        
        if (!empty($student->email)) {
            $emails[] = $student->email;
        }

        // Si hay múltiples emails separados por comas o punto y coma
        if (str_contains($student->email, ',')) {
            $emails = array_merge($emails, array_map('trim', explode(',', $student->email)));
        } elseif (str_contains($student->email, ';')) {
            $emails = array_merge($emails, array_map('trim', explode(';', $student->email)));
        }

        return array_unique(array_filter($emails));
    }

    /**
     * Obtener estadísticas de validación
     */
    public function getValidationStatistics(): array
    {
        try {
            $externalDb = $this->connectToExternalDb();
            
            $totalStudents = $externalDb->table('email')->count();
            $studentsWithInstitutionalEmail = $externalDb->table('email')
                ->where('email', 'like', '%@usmp.pe')
                ->count();

            return [
                'total_students' => $totalStudents,
                'with_institutional_email' => $studentsWithInstitutionalEmail,
                'without_institutional_email' => $totalStudents - $studentsWithInstitutionalEmail
            ];

        } catch (\Exception $e) {
            Log::error('Error obteniendo estadísticas', [
                'error' => $e->getMessage()
            ]);

            return [
                'total_students' => 0,
                'with_institutional_email' => 0,
                'without_institutional_email' => 0
            ];
        }
    }
} 
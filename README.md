# FinLogix Austral SpA · TI3062 · Unidad 4

LogixPortal (Nginx, puerto 8080) y LogixPay-API (Flask, puerto 8000) se ejecutan sin privilegios. El portal es informativo y las liquidaciones son ficticias.

| Método | Ruta | Acceso |
|---|---|---|
| GET | /health | Público |
| POST | /api/v1/auth/login | JSON con username y password |
| GET | /api/v1/liquidaciones | Bearer de 15 minutos |

Cada push ejecuta los tres controles en GitHub Actions. La publicación en AWS requiere una ejecución manual separada.

## Evidencias para el informe

1. En Actions → FinLogix DevSecOps abre la ejecución del push. Captura el resumen con SHA, número de ejecución, tres controles verdes y autorización aprobada. Despliegue AWS se omite en la validación normal.
2. Expande los registros de Gitleaks y cfn-lint. Captura el resultado de cada herramienta. cfn-lint valida la estructura de CloudFormation y sus propiedades. El análisis de seguridad de la infraestructura requeriría controles adicionales.
3. En Gate 3 captura la construcción, los UID distintos de cero y los resultados HTTP. Captura las líneas de Trivy de ambas imágenes con el filtro CRITICAL y los totales reales. Si hay hallazgos críticos, actualiza las bases o dependencias afectadas y repite.
4. En Run workflow elige main y marca solo prueba_bloqueo. El marcador vive en el runner y una regla adicional de Gitleaks lo identifica. Las reglas predeterminadas siguen activas. Captura la regla finlogix-ti3062, el archivo prueba-ti3062.txt y el código 1. Captura el resumen con Gate 1 rojo y Autorizacion de despliegue omitida por dependencia. Los otros dos controles corren en paralelo. Un fallo de descarga o de permisos no demuestra esta prueba.
5. Inicia un Run workflow nuevo sin marcar opciones para mostrar la recuperación. Re-run jobs repetiría las entradas anteriores. La prueba demuestra el bloqueo del pipeline por una regla controlada. AWS tiene además su propia condición manual. Evita afirmar que se desplegó AWS o que se bloqueó un merge sin evidencia de esas acciones.

## AWS opcional y con costo

Los controles funcionan sin credenciales AWS. Activa desplegar únicamente en una cuenta autorizada. Un Learner Lab puede limitar IAM, OIDC, NAT, EC2 o CloudTrail.

- En us-east-1 crea dos repositorios privados de ECR llamados logixportal y logixpay-api. Reserva el nombre de trail finlogix-ti3062 para la pila.
- En Systems Manager → Parameter Store crea tres SecureString estándar con la clave administrada aws/ssm. Usa /finlogix/user para el usuario de demostración, /finlogix/password para una contraseña aleatoria de al menos 16 caracteres y /finlogix/signing para una clave independiente de al menos 32 caracteres. Evita saltos de línea. Los nodos leen los valores al iniciarse por primera vez. Una rotación requiere recrear los contenedores con los valores nuevos.
- Prepara un certificado ACM emitido en us-east-1 para un dominio bajo tu control. En Settings → Environments crea aws y limita los despliegues a main. Define las variables AWS_ROLE_ARN y ACM_CERT_ARN. Configura en AWS la confianza OIDC de GitHub con audiencia sts.amazonaws.com y sujeto repo:PROPIETARIO/REPOSITORIO:environment:aws. Restringe quién puede modificar main y aprobar el entorno.
- El rol de despliegue necesita permisos para consultar parámetros, publicar en esos dos repositorios, operar CloudFormation y aprovisionar los recursos de la plantilla, incluido pasar el rol de EC2 y consultar la salud de los grupos. Es independiente del perfil de los nodos. Revisa estos permisos con el administrador de la cuenta.
- Ejecuta Run workflow desde main con solo desplegar marcado. Apunta el nombre cubierto por el certificado al valor AlbDns de Outputs mediante un alias DNS. Prueba por HTTPS las rutas / y /health. Cada nodo aloja ambos servicios. Un único NAT da salida a las dos subredes privadas y constituye un punto único de falla.
- Al terminar elimina la pila finlogix-ti3062 si corresponde. NAT, ALB y EC2 generan costos mientras existen. El bucket de auditoría se conserva. Revisa sus versiones, ECR, SSM y demás recursos previos conforme a las reglas del laboratorio.


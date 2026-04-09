# Backend Rules

1. Thin route handlers
- Routes should parse input, call services, and return response.
- Keep business logic out of route modules.

2. Business logic in services
- Place domain logic in `app/services/`.
- Make services reusable across API and background tasks.

3. Provider isolation
- Keep AI provider integrations behind adapter interfaces in `app/ai/providers/`.
- Route/service code should not depend on provider-specific SDK calls directly.

4. Logging
- Configure centralized logging in startup.
- Log errors with useful context (trace ID, route, operation), never secrets.

5. Health endpoint
- Expose health route (`/api/v1/health`) for readiness checks.
- Keep it lightweight and dependency-safe.

6. CORS setup
- Configure CORS origins from settings.
- Avoid wildcard origins in production defaults.

7. Safe exception handling
- Return consistent structured errors.
- Convert uncaught exceptions to sanitized server errors.

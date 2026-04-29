# Architecture Notes

## Request Flow

1. A client authenticates with JWT.
2. The protected LLM endpoint receives a normalized chat request.
3. `UsageService` resolves the selected provider through `services.llm.factory`.
4. The provider adapter performs the external API call and returns a normalized response payload.
5. The usage record is persisted to PostgreSQL for both success and failure outcomes.
6. Usage endpoints read aggregated data through the repository layer.

## Design Principles

- Provider-specific code stays inside provider adapters.
- API endpoints depend on services, not SDK clients.
- Repositories isolate persistence logic from route handlers.
- Pydantic schemas define the external API contract.
- Settings are centralized and strongly typed.

## Extensibility

To add a provider, extend only:

- `app/core/config.py`
- `app/services/llm/<provider>_provider.py`
- `app/services/llm/factory.py`
- `app/services/llm/cost_calculator.py`
- provider-specific tests

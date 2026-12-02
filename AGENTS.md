# Photo Gallery Agent Guide

## Project Snapshot
- Multi-user photography portfolio app with a React frontend and Spring Boot backend.
- Public visitors browse profiles, albums, and photos; authenticated owners manage uploads, albums, profiles, and metadata.
- Photos are stored on disk; metadata lives in PostgreSQL normally and H2 in dev/test flows.

## Repository Layout
- `frontend/` - Vite + React + TypeScript app.
- `backend/` - Spring Boot 4 / Java 17 REST API.
- `backend/src/main/resources/application.yml` - shared non-secret backend defaults.
- `backend/src/main/resources/application-dev.yml` - dev-profile overrides for H2 and local testing.
- `.env.server` and `.env.local` (repository root) - ignored environment-specific config for the backend; template: `.env.server.example`.
- `rag-service/` - Python FastAPI AI assistant (RAG over `knowledge-base/`, LangChain + Ollama + pgvector).
- `docker-compose.yml` (repository root) - local Postgres plus the AI assistant containers; run compose commands from the root and always name the service.
- `.env` (repository root) - ignored; the AI assistant's database passwords, read automatically by docker compose. Template: `.env.example`.
- `rag-service/deploy.sh` - server deploy of the AI assistant (pull, build, re-index, retrieval eval as a quality gate, release), run by the Jenkins stage "Deploy AI assistant".
- Retrieval eval: `docker compose run --rm rag python eval_retrieval.py` from the root; set `EVAL_MIN_HIT_RATE=0.90` to make it fail below 90% at top 4.
- `storage/` - local photo storage root.
- Top-level `package.json` is not the main app entry point; use `frontend/package.json` for frontend work.

## Rules Files
- No `.cursor/rules/`, `.cursorrules`, or `.github/copilot-instructions.md` files were found during analysis.
- If any are added later, merge them into this guide and treat them as higher-priority repo rules.

## Setup Commands
- Frontend install: `cd frontend && npm install`
- Backend bootstrap/test: `cd backend && ./mvnw test`
- Backend Windows wrapper: `cd backend && mvnw.cmd test`
- Preferred tools: `npm` for frontend, Maven Wrapper for backend.

## Frontend Commands
- Dev server: `cd frontend && npm run dev`
- Production build: `cd frontend && npm run build`
- Lint all files: `cd frontend && npm run lint`
- Lint one file: `cd frontend && npm run lint -- src/components/PhotoCard.tsx`
- Preview build: `cd frontend && npm run preview`
- No frontend test runner is configured yet in `frontend/package.json`.

## Backend Commands
- Run backend: `cd backend && ./mvnw spring-boot:run`
- Run backend with H2 dev profile (bash): `cd backend && SPRING_PROFILES_ACTIVE=dev ./mvnw spring-boot:run`
- Run backend with H2 dev profile (PowerShell): `cd backend; $env:SPRING_PROFILES_ACTIVE="dev"; ./mvnw spring-boot:run`
- Run all tests: `cd backend && ./mvnw test`
- Run one test class: `cd backend && ./mvnw -Dtest=BackendApplicationTests test`
- Run one test method: `cd backend && ./mvnw -Dtest=BackendApplicationTests#contextLoads test`
- Build jar: `cd backend && ./mvnw clean package`
- Build without tests: `cd backend && ./mvnw -DskipTests package`

## Validation Expectations
- Frontend-only work: run `npm run lint` and `npm run build` unless the task is tiny.
- Backend-only work: run `./mvnw test` at minimum.
- Cross-stack changes: run frontend build/lint and backend tests.
- If a command cannot run, explain why and give the exact follow-up command.

## Current Testing Reality
- Backend tests live in `backend/src/test/java/com/letmelens/backend/`: `BackendApplicationTests` (Spring context), `controller/PublicSiteControllerTest` (sitemap) and `register/LocalStorageServiceTest` (file storage). Coverage is still thin.
- Frontend currently has zero automated tests, so do not claim strong coverage.

## Architecture Notes
- Frontend routing is centralized in `frontend/src/router.tsx`.
- Frontend data fetching lives mostly in `frontend/src/api/*.ts` through `httpJson` in `frontend/src/api/http.ts`.
- Shared frontend API types live in `frontend/src/types/types.ts`.
- Backend follows controller -> service -> repository, with DTO records and static `from(...)` mappers.
- Backend code lives in the `com.letmelens.backend` package; controllers are under `backend/src/main/java/com/letmelens/backend/controller`.

## Security Routing Notes
- Management controllers are mounted under `/api/manage/...`; `SecurityConfig` requires authentication for `/api/manage/**`, and services check ownership through `CurrentUserService` and `AccessService`.
- `GET`/`HEAD` on `/api/public/**` and everything under `/api/auth/**` are open.
- `AdminController` is mounted at `/api/admin/` (only `GET /api/admin/countries` today). `SecurityConfig` has no rule for `/api/admin/**` and no `anyRequest()` fallback, so add an explicit rule before adding admin endpoints.
- Verify the intended namespace before changing auth or admin flows.

## Frontend Style
- The frontend uses TypeScript strict mode; keep code compatible with `strict`, `noUnusedLocals`, and `noUnusedParameters`.
- Prefer precise types over `any`; reuse or extend `frontend/src/types/types.ts` for shared API shapes.
- Use `import type` for type-only imports.
- Prefer named exports for reusable components/hooks/helpers and default exports for route pages/layouts.
- Keep fetch logic in `frontend/src/api/` rather than scattering `fetch` calls through UI components.
- Reuse `httpJson<T>()` for JSON requests unless the response shape forces a different helper.
- Keep route params aligned with existing names such as `context`, `photoId`, and `albumId`.

## Frontend Imports, Naming, and Formatting
- Import order is mixed today; when editing, prefer third-party imports, internal modules, type-only imports, then CSS imports last.
- Do not mass-reformat untouched files just to normalize style.
- Components and types use PascalCase; hooks use `useCamelCase`; utilities and locals use camelCase.
- Constants that are truly constant use SCREAMING_SNAKE_CASE.
- CSS classes are plain CSS and tend to be descriptive or BEM-like; stay consistent within the file.
- Keep JSX readable, use early returns for loading/error states, and avoid deep ternaries.
- Keep comments sparse; add them only when a block is non-obvious.

## Frontend State and Error Handling
- Existing pages commonly use `useEffect` + `useState` for fetching and explicit loading/error state.
- When a fetch depends on route params, include the relevant param in the effect dependency list.
- If a component only transforms fetched data, keep the actual fetch in the page/container layer.
- `httpJson` throws `Error` with status text and body on non-OK responses; components usually surface `error.message` directly.
- Do not swallow fetch failures silently.

## Backend Style
- Use constructor injection via Lombok `@RequiredArgsConstructor` and `private final` fields.
- Keep controllers thin: parse input, delegate to services, and return DTOs or `ResponseEntity`.
- Put validation, business rules, and transactional work in services.
- Keep persistence and query concerns in repositories that extend `JpaRepository`.
- Prefer DTO `record`s at API boundaries instead of exposing entities directly.
- Use `UUID` for entity ids and request path ids where the model already does.
- Use `@Transactional(readOnly = true)` for reads and `@Transactional` for mutations.
- Reuse `CurrentUserService` and `AccessService` for auth-sensitive operations.

## Backend Imports, Naming, and Formatting
- Avoid adding new wildcard imports even though a few existing files still use them.
- Lombok is already standard here for entities and constructor injection; follow that style instead of writing boilerplate accessors.
- Keep annotations grouped at the top of the class in a stable order.
- Controllers end with `Controller`, services with `Service`, repositories with `Repository`.
- Request and response DTOs use noun-based names like `SignupRequest`, `AlbumResponse`, and `MainPhotoResponse`.
- Enum constants use uppercase with underscores; mapper factories are usually `from(...)` static methods.

## Backend Validation and Errors
- The codebase commonly throws `IllegalArgumentException` for validation failures and `AccessDeniedException` for authorization failures.
- `controller/ApiExceptionHandler` (`@RestControllerAdvice`) turns exceptions into a JSON body `{"message": ...}` with a status: `IllegalArgumentException` and `DataIntegrityViolationException` 400, `BadCredentialsException`/`AuthenticationException` 401, `AccessDeniedException`/`DisabledException` 403, upload too large 413, too many code or reset requests 429, mail failures 503.
- Prefer consistent service-level validation over controller-level ad hoc checks.
- Add new exception mappings in `ApiExceptionHandler` rather than sprinkling `try/catch` blocks through controllers.
- Keep error messages clear because clients often surface them directly.

## Persistence and Domain Model
- JPA entities live under `model/...` and commonly use Lombok builders.
- Some normalization already happens in entity lifecycle hooks, for example photo city/country normalization.
- Keep nullable vs required fields aligned with existing JPA annotations and validation constraints.
- When adding derived fields or storage keys, update persistence and DTO mapping together.

## Security and Sensitive Data
- Treat `.env.server`, `.env.local`, `.env` (all at the repository root), and mail/auth settings as sensitive configuration.
- Do not duplicate secrets into code comments, docs, tests, or commits.
- Prefer environment-specific overrides or ignored local config for new secrets.
- `.env` is intended to remain ignored.

## Agent Workflow
- Read the local area before editing; formatting is inconsistent, so follow nearby patterns carefully.
- Make focused changes rather than broad cleanup unless the task explicitly asks for refactoring.
- Keep style improvements incremental and low-risk inside files you already touch.
- Call out noteworthy inconsistencies instead of silently rewriting architecture.
- If you add commands, scripts, or new repo rules, update this file in the same change.

## Repo Agent Catalog
- Reusable agent definitions (OpenCode subagents) live in `.opencode/agents/`; `README_agents.md` describes them.
- Available agents: `front-end` (frontend code under `frontend/` only) and `test-agent` (tests only, no production code).
- Keep task handoffs narrow: frontend-only, backend-only, cross-stack, security review, or documentation.

## Good Defaults For Agents
- Frontend feature: add/update API helper, shared type, page/component, CSS, then run lint/build.
- Backend feature: add DTO if needed, service logic, controller wiring, repository query, then run tests.
- Cross-stack change: update backend DTO/route first, then frontend API/types, then verify both sides.

## Project Clarity
- Yes, the project structure is clear enough to work effectively.
- The main gaps are inconsistent formatting, sparse tests, and the missing security rule for `/api/admin/**`.
- Prioritize correctness and minimal-risk improvements over cosmetic cleanup.

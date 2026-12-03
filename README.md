# letMeLens

**Portfolios made especially for photographers.**

letMeLens is a multi-user photography portfolio platform. A photographer signs up, uploads photos, groups them into collections, and gets a public gallery at `letmelens.com/<profile-link>` to share with clients, friends or recruiters. A self-hosted AI assistant answers visitors' questions about the site.

Built with React, TypeScript, Spring Boot, PostgreSQL and a Python RAG service (FastAPI, LangChain, Ollama, pgvector).

- Live site: [letmelens.com](https://www.letmelens.com)
- Example gallery: [letmelens.com/satea-almallouhi](https://www.letmelens.com/satea-almallouhi)

![Public gallery: collections carousel and justified photo grid](public/images/photos_albums_letmelens.png)

## Portfolio Notice

This repository is a public portfolio project and is not open source.
Source code is visible for review and evaluation only.
Reuse, copying, modification, or redistribution of any part of this codebase is not permitted without prior written permission.

## Contents

- [A quick tour](#a-quick-tour)
- [Features](#features)
- [Tech stack](#tech-stack)
- [Architecture](#architecture)
- [Local development](#local-development)
- [AI assistant](#ai-assistant-rag-service)
- [CI/CD](#cicd)
- [Testing status](#testing-status)
- [Routes](#routes)
- [Repository layout](#repository-layout)

## A quick tour

### Public gallery

Each photographer gets a gallery page with full-width slides at the top, their bio and social links, a row of **Collections**, and a justified **Photos** grid.

### Photo viewer

Clicking a photo opens it in a viewer over the page, with arrows to move through the collection, full-screen zoom, and the title, place, year and photographer underneath. **More details** shows the description and themes. The owner also sees **Edit photo** and **Delete photo**.

![Photo viewer with navigation arrows, zoom hint and photo details](public/images/openphoto_and_scroll.png)

### AI assistant

A chat button on every page opens the letMeLens assistant. It answers questions about using the site and about its creator, streams the answer word by word, and says it does not know rather than guessing.

![The letMeLens assistant answering questions over a public gallery](public/images/letmelens-assistant.png)

### Sign in and My Studio

Owners sign in with email and password or with Google, then manage everything from **My Studio**: photos, collections, profile, slides, statistics and account settings.

<table>
  <tr>
    <td><img src="public/images/signIn_letmelens.png" alt="Sign-in page with Google and email options" width="380"></td>
    <td><img src="public/images/Order_almbum_letmelens_.png" alt="Collection editor with drag-and-drop photo order" width="380"></td>
  </tr>
  <tr>
    <td align="center"><b>Sign in</b>: Google or email and password</td>
    <td align="center"><b>Collections</b>: drag photos to reorder them</td>
  </tr>
  <tr>
    <td><img src="public/images/letmelens-portfolio.png" alt="Profile configuration: display name, bio and primary color" width="380"></td>
    <td><img src="public/images/statistics_letmelens.png" alt="Portfolio statistics with all-time, 30-day and daily visits and a monthly chart" width="380"></td>
  </tr>
  <tr>
    <td align="center"><b>Profile</b>: name, bio, social links and colors</td>
    <td align="center"><b>Statistics</b>: visits over time, monthly or yearly</td>
  </tr>
</table>

## Features

### For visitors

- Marketing home page with an example gallery and a privacy page
- Public gallery per photographer at `/:slug`, with auto-scrolling slides, bio, social links and contact
- Collection pages and a justified photo grid that adapts to phones, tablets and computers
- Photo viewer with collection arrows, full-screen zoom, details and **Related photos** (same photographer, favouring the same themes, country and city)
- A shareable link for every gallery, collection and photo
- The AI assistant on every page

### For photographers (My Studio)

- **Upload**: drag several photos at once into an upload queue (JPEG, PNG or WEBP, up to 15 MB each); duplicates and unsupported files are skipped
- **Automatic year**: the capture year is read from the photo's camera data (EXIF) when available
- **Photo details**: title, description, country, city and year, editable at any time
- **Collections**: create, rename, delete, add or remove photos, and reorder both collections and photos by drag and drop
- **Slides**: choose and order the photos shown at the top of the gallery (falls back to the first photos of the grid)
- **Profile**: display name, bio, primary color, public email and social links
- **Statistics**: visits today, in the last 30 days and all time, with a monthly or yearly chart and a zoom brush
- **Account**: change the profile link, change the password, or delete the account with all its photos
- Every order change saves automatically

### Accounts and security

- Email and password sign-up with email verification
- Forgot and reset password flow by email
- Google sign-in (OAuth 2) when credentials are configured
- Session-based auth with Spring Security; management endpoints require sign-in and check ownership
- Only essential sign-in cookies

### Search engines and sharing

- The backend serves the HTML shell with page titles, descriptions and preview images for galleries, collections and photos, so shared links look right on social networks
- `robots.txt` and a `sitemap.xml` listing galleries, collections and photos

### Engineering

- Self-hosted RAG assistant with a retrieval evaluation set of 211 questions, used as a release gate
- OpenAPI documentation (Swagger UI) and Postman collections for the REST API
- Jenkins pipeline that builds, lints, deploys and verifies the site and the assistant on every push to `main`

## Tech stack

### Frontend

- React 18, TypeScript, Vite
- React Router 7
- Bootstrap 5 and Radix UI
- `@dnd-kit` for drag-and-drop ordering
- `react-photo-album`, `react-photo-view` and PhotoSwipe for the grid and viewer
- Embla Carousel for slides and collection rows
- Recharts for statistics
- `exifr` to read the capture year from photos

### Backend

- Java 17, Spring Boot 4
- Spring MVC, Spring Data JPA, Spring Security, OAuth 2 client, Validation, Mail
- PostgreSQL 16 (H2 for the dev profile)
- Lombok
- Thumbnailator for image resizing
- springdoc-openapi for API documentation

### AI assistant

- Python, FastAPI, LangChain
- Ollama running `qwen3-embedding:0.6b` (embeddings) and `qwen3.5:2b-q4_K_M` (answers), CPU only
- PostgreSQL with pgvector for the vectors
- A Markdown knowledge base in `knowledge-base/`

### Infrastructure

- Docker Compose for PostgreSQL and the assistant's services
- Nginx in front of the site on the server
- Jenkins for CI/CD

## Architecture

```mermaid
flowchart LR
    B[Browser] --> N[Nginx]
    N -->|static files| F[React app]
    N -->|"/api/**, page shell"| S[Spring Boot API]
    N -->|"/api/chat"| R[RAG API<br/>FastAPI]
    S --> P[(PostgreSQL)]
    S --> D[(Photo storage<br/>on disk)]
    R --> V[(pgvector)]
    R --> O[Ollama<br/>Qwen models]
    I[Indexer<br/>rag-ingest] --> V
    I --> O
    K[knowledge-base/*.md] --> I
```

- Public gallery data is served from `/api/public/**`, auth from `/api/auth/**`, and owner management from `/api/manage/**`.
- The frontend talks to the backend through `httpJson()` in `frontend/src/api/http.ts`.
- Public HTML routes like `/:slug`, `/:slug/album/:albumId` and `/:slug/photo/:photoId` are also handled by the backend, so it can inject SEO and preview metadata before the frontend takes over.
- Photo files are stored on disk; metadata is stored in the database.
- The assistant's chat API only has read access to the vectors; a separate indexing job writes them.

## Local development

Use `frontend/package.json` for frontend commands. The top-level `package.json` is not the application entry point.

### 1. Install dependencies

```bash
cd frontend
npm install
```

The backend uses the Maven wrapper committed in the repo.

### 2. Configure the backend environment

Create the env file from the example at the repository root:

```bash
cp .env.server.example .env.server
```

Optionally, create `.env.local` next to it for machine-specific overrides.

Main variables:

- `SPRING_DATASOURCE_URL`, `SPRING_DATASOURCE_USERNAME`, `SPRING_DATASOURCE_PASSWORD`
- `APP_FRONTEND_BASE_URL`
- `APP_STORAGE_LOCAL_ROOT_PATH`
- `SPRING_MAIL_*` for the email flows
- `SPRING_SECURITY_OAUTH2_CLIENT_REGISTRATION_GOOGLE_*` for Google sign-in
- `SPRINGDOC_ENABLED=true` to turn on the OpenAPI docs (off by default)

Notes:

- `.env.server` and `.env.local` are ignored by git and hold real local or server values only.
- `.env.local` is loaded after `.env.server`, so it is the right place for overrides.
- Spring finds them whether it runs from the repository root or from `backend/`.

### 3. Start PostgreSQL

From the repository root:

```bash
docker compose up -d db
```

Always name the service: a plain `docker compose up -d` would also start the AI assistant's containers.

### 4. Run the backend

With PostgreSQL:

```bash
cd backend
./mvnw spring-boot:run
```

With the in-memory H2 dev profile (OpenAPI docs on at `/swagger-ui.html`):

```bash
cd backend
SPRING_PROFILES_ACTIVE=dev ./mvnw spring-boot:run
```

PowerShell equivalent:

```powershell
cd backend
$env:SPRING_PROFILES_ACTIVE="dev"
./mvnw spring-boot:run
```

### 5. Run the frontend

```bash
cd frontend
npm run dev
```

Frontend API calls use `VITE_API_BASE_URL` if provided, otherwise `http://localhost:8080`.
During development, Vite proxies `/api/chat` to the assistant on `http://localhost:8000` and the rest of `/api` to `http://localhost:8080`.

## AI assistant (rag-service)

The assistant is a RAG chatbot (retrieval-augmented generation):

1. **Search**: the knowledge base is cut into passages along its headings, each passage is turned into a vector, and the 6 passages closest to the question are found in pgvector. Passages that are not close enough are ignored.
2. **Answer**: a small Qwen model, run by Ollama without a GPU, writes a short answer from those passages only. The answer is streamed to the chat widget as NDJSON, and the widget has a **Stop** button.

It runs as four Docker Compose services: `ollama`, `rag` (the chat API), `ragdb` (pgvector) and `rag-ingest` (the indexer). The widget is on in development; a production build shows it only when built with `VITE_CHAT_ENABLED=true`.

### Run it locally

From the repository root:

```bash
cp .env.example .env          # then fill in the three passwords
docker compose up -d ollama ragdb
docker compose exec ollama ollama pull qwen3-embedding:0.6b
docker compose exec ollama ollama pull qwen3.5:2b-q4_K_M
docker compose run --rm rag-ingest   # embeds the knowledge base (only changed docs on later runs)
docker compose up -d --build rag
```

The chat API then listens on `http://localhost:8000` (`/health` and `/api/chat`).

### Retrieval evaluation

`knowledge-base/_eval/` holds 211 questions written the way visitors type them, in English and French: 179 the assistant must answer and 32 it must refuse (personal data, prompt injection, invented features, off-topic). In December 2026 the right passage was among the 6 sent to the model for 99% of the questions (98% within the first 4) and first for 85%.

```bash
docker compose run --rm rag python eval_retrieval.py
```

Set `EVAL_MIN_HIT_RATE=0.90` to make it fail below 90% at top 4, as the deployment does.

## CI/CD

`Jenkinsfile` runs on every push to `main`:

1. **Backend Build**: `./mvnw clean package` (includes the tests)
2. **Frontend Build**: `npm ci`, `npm run lint`, then a production build with the chat enabled
3. **Deploy Frontend** and **Deploy Backend**: copy the build to the web root and restart the backend service
4. **Verify**: wait for the backend and check the public pages respond
5. **Deploy AI assistant**: `rag-service/deploy.sh` rebuilds the image, re-embeds only the changed documents, runs the retrieval evaluation as a quality gate, and releases the new chat API only if it passes

## Testing status

Automated coverage is still light.

- **Backend**: Spring context test, `PublicSiteControllerTest` (sitemap) and `LocalStorageServiceTest` (file storage)
- **API**: Postman collections in `postman/`, generated from the OpenAPI spec
- **AI assistant**: the retrieval evaluation above
- **Frontend**: no automated test runner yet

Recommended validation:

- Frontend work: `cd frontend && npm run lint && npm run build`
- Backend work: `cd backend && ./mvnw test`
- Cross-stack work: run both

### Useful commands

```bash
cd frontend
npm run dev
npm run lint
npm run build
npm run preview
```

```bash
cd backend
./mvnw test
./mvnw -Dtest=BackendApplicationTests test
./mvnw spring-boot:run
./mvnw clean package
./mvnw -DskipTests package
```

## Routes

### Frontend pages

- `/`, `/privacy`
- `/signup`, `/login`, `/verify-email`, `/forgot-password`, `/reset-password`
- `/:slug`, `/:slug/album/:albumId`, `/:slug/photo/:photoId`
- `/:slug/manage/*` (My Studio)

### API groups

- `/api/auth/**`: sign-up, sign-in, verification and password reset
- `/api/public/**`: public galleries, collections and photos
- `/api/manage/**`: owner management (requires sign-in)
- `/api/chat`: the AI assistant (rag-service)

## Repository layout

```text
photo_gallery/
|- frontend/              # React app
|- backend/               # Spring Boot API, auth, SEO page shell and storage
|- rag-service/           # Python FastAPI AI assistant, indexer, eval and deploy script
|- knowledge-base/        # Markdown docs the assistant answers from, plus its eval set
|- postman/               # Postman collections and environments for the API
|- public/images/         # README screenshots
|- Jenkins/               # CI-related files
|- manual/                # project notes and manual assets
|- docker-compose.yml     # local PostgreSQL and the AI assistant's services
|- Jenkinsfile            # CI/CD pipeline
|- AGENTS.md              # agent and workflow guidance
```

Key files:

- `frontend/src/router.tsx`: top-level routing
- `frontend/src/layouts/components/popup/GalleryShell.tsx`: gallery, album, photo and manage routes
- `frontend/src/api/`: frontend API layer
- `frontend/src/components/chat/ChatWidget.tsx`: the assistant's chat window
- `backend/src/main/java/com/letmelens/backend/controller/`: REST and public site controllers
- `backend/src/main/resources/application.yml` and `application-dev.yml`: backend defaults and H2 dev overrides
- `rag-service/app/`: chat API (`main.py`), knowledge base loading (`kb.py`) and indexer (`ingest.py`)
- `.env.server.example` and `.env.example`: templates for the backend and the assistant's secrets

## Deployment notes

- The site runs with PostgreSQL and local file storage; the default storage root is `./storage`, overridden by `APP_STORAGE_LOCAL_ROOT_PATH`.
- The backend supports forwarded headers via `SERVER_FORWARD_HEADERS_STRATEGY` for reverse-proxy deployments.
- Preview metadata depends on the frontend shell assets being reachable by the backend.

## Project identity

The product name in the UI is `letMeLens` (home page title: `letMeLens. Share what matters to you`).
The marketing navbar wordmark stays `Let me Lens`, rendered in spaced capitals as `LET ME LENS`.
The repository name remains `photo_gallery`.

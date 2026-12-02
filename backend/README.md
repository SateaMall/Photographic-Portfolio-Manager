## Config model

- `src/main/resources/application.yml` contains shared, non-secret defaults and imports optional env files.
- `src/main/resources/application-dev.yml` contains only dev-profile overrides like the in-memory H2 datasource.
- `.env.server` and `.env.local` at the repository root stay ignored and hold real local or server-only values (found whether Spring runs from the root or from `backend/`).
- Production can also provide the same values through the systemd environment file.
- `APP_FRONTEND_PREVIEW_SOURCE_URL` can point at the frontend HTML source the backend should reuse when it injects preview metadata for public pages. It defaults to `APP_FRONTEND_BASE_URL`.

## Local dev

PowerShell:

```powershell
$env:SPRING_PROFILES_ACTIVE="dev"
mvn spring-boot:run
```

Local-only overrides can go in `.env.local` at the repository root.
That file is loaded after `.env.server`, so values like `APP_FRONTEND_BASE_URL=http://localhost:5173` can stay local.

If public gallery routes are rendered through the backend for crawler-friendly previews, keep the frontend assets reachable from the URL configured in `APP_FRONTEND_PREVIEW_SOURCE_URL`.

## Upload test

```powershell
curl.exe -F "file=@C:\Users\Satea AlMallouhi\Desktop\pic\Les Traces & Nous FR\Une_foule_vers_le_ciel.jpg" `
  -F "owner=Satea" `
  http://localhost:8080/api/admin/photos
```

    

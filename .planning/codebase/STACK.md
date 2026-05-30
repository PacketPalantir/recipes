# Technology Stack

**Analysis Date:** 2026-05-30

## Languages

**Primary:**
- Python 3.13 - Backend API server, business logic
- JavaScript/TypeScript (ES2020+) - Frontend Vue3 application
- SQL - PostgreSQL database queries

**Secondary:**
- YAML - Kubernetes configuration, CI/CD workflows
- HTML/CSS - Template rendering, styling

## Runtime

**Environment:**
- Python 3.13 with Alpine Linux 3.23 (containerized)
- Node.js 22 - Frontend build tooling
- PostgreSQL - Primary database (with SQLite fallback for development)

**Package Manager:**
- pip - Python dependency management
- Yarn - JavaScript/Node dependencies (see `vue3/yarn.lock`)

## Frameworks

**Core Backend:**
- Django 5.2.13 - Web application framework with REST capabilities
- Django REST Framework 3.17.1 - REST API construction and serialization
- drf-spectacular 0.29.0 - OpenAPI 3.0 schema generation and Swagger UI

**Frontend:**
- Vue 3.5.13 - Reactive UI framework
- Vue Router 4.5.0 - Client-side routing
- Pinia 3.0.2 - State management (reactive store)
- Vuetify 3.11.8 - Material Design component library

**Testing:**
- pytest 8.4.2 - Python test runner
- pytest-django 4.11.1 - Django test fixtures and utilities
- pytest-xdist 3.8.0 - Parallel test execution
- pytest-cov 6.2.1 - Code coverage reporting
- pytest-html 4.1.1 - HTML test report generation
- pytest-asyncio 1.1.0 - Async test support

**Build/Dev:**
- Vite 8.0.5 - Frontend build tool with HMR
- vite-plugin-vue 6.0.0 - Vue 3 compilation support
- vite-plugin-pwa 1.2.0 - Progressive Web App support
- Workbox (v7.4.0) - Service worker tooling for PWA

**Code Quality:**
- flake8 7.3.0 - Python linting
- yapf 0.40.2 - Python code formatting (via pyproject.toml)
- Prettier (configuration in `.prettierrc`) - JavaScript/Vue formatting

## Key Dependencies

**Critical Backend:**
- djangorestframework 3.17.1 - REST API framework
- django-oauth-toolkit 2.4.0 - OAuth2 authentication provider
- django-allauth 65.15.0 - Social authentication and email management with MFA support
- psycopg2-binary 2.9.10 - PostgreSQL database driver
- gunicorn 23.0.0 - Production WSGI server

**Infrastructure & Storage:**
- django-storages 1.14.6 - Abstract storage backend (S3-ready)
- boto3 1.41.5 - AWS S3 client for file storage
- redis 7.1.0 - Cache backend (optional, with hiredis 3.3.0 for speed)
- whitenoise 6.12.0 - Static file serving in production

**Authentication & Authorization:**
- python-ldap 3.4.5 - LDAP directory integration
- django-auth-ldap 5.3.0 - LDAP authentication backend
- python3-saml 1.16.0 - SAML 2.0 authentication
- pyjwt 2.12.1 - JWT token handling

**AI Integration:**
- litellm 1.83.3 - LLM provider abstraction (OpenAI, Claude, Ollama, etc.)
- stripe 14.0.0 - Payment processing (for hosted deployments)

**Content Parsing & Integration:**
- recipe-scrapers 15.11.0 - Web scraping for recipe extraction
- beautifulsoup4 4.12.3 - HTML parsing
- lxml 6.0.2 - XML/HTML processing
- icalendar 7.0.3 - iCalendar format support for shopping lists
- webdavclient3 3.14.6 - WebDAV protocol support (Nextcloud sync)

**Frontend Dependencies:**
- luxon 3.7.2 - Date/time manipulation (timezone-aware)
- vue-i18n 11.2.8 - Internationalization
- vuedraggable 4.1.0 - Drag-and-drop support
- vue-draggable-plus 0.6.0 - Enhanced dragging
- @vueform/multiselect 2.6.11 - Multi-select component
- @vueuse/core 14.1.0 - Vue composition utilities
- mavon-editor 3.0.1 - Markdown editor
- vue-simple-calendar 7.1.0 - Calendar component
- @fortawesome/fontawesome-free 6.7.2 - Icon library

**Security & Validation:**
- cryptography 46.0.7 - Cryptographic operations
- bleach 6.2.0 - HTML sanitization
- django-crispy-forms 2.4 - Form rendering
- django-hCaptcha 0.2.0 - reCAPTCHA alternative

**Monitoring & Observability:**
- django-prometheus 2.4.1 - Prometheus metrics export
- django-debug-toolbar 6.2.0 - Development debugging (dev only)

**Utilities:**
- Markdown 3.8.1 - Markdown parsing
- Pillow 12.2.0 - Image processing
- requests 2.33.0 - HTTP client library
- requests-hardened 1.2.0 - HTTP client with security hardening
- requests-oauthlib 2.0.0 - OAuth authentication
- six 1.17.0 - Python 2/3 compatibility
- python-dotenv 1.1.1 - Environment variable loading
- pyyaml 6.0.3 - YAML parsing
- inflection 0.5.1 - Singularize/pluralize utilities
- thefuzz 0.22.1 - Fuzzy string matching
- pytubefix 10.3.8 - YouTube video info extraction
- frappe-client 0.1.0.dev0 - Frappe ERPNext integration

## Configuration

**Environment Variables (Managed via os.getenv):**
- Application: `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `SCRIPT_NAME`
- Database: `DATABASE_URL` or individual `POSTGRES_HOST`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_PORT`, `DB_ENGINE`
- Cache: `REDIS_HOST`, `REDIS_PORT`, `REDIS_USERNAME`, `REDIS_PASSWORD`
- Authentication: `LDAP_AUTH`, `AUTH_LDAP_*`, `SOCIALACCOUNT_PROVIDERS`, `REMOTE_USER_AUTH`
- Storage: `S3_ACCESS_KEY`, `S3_SECRET_ACCESS_KEY`, `S3_BUCKET_NAME`, `S3_REGION_NAME`, `S3_ENDPOINT_URL`, `S3_CUSTOM_DOMAIN`, `MEDIA_URL`, `MEDIA_ROOT`
- Email: `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL`, `DEFAULT_FROM_EMAIL`
- AI: `SPACE_AI_ENABLED`, `SPACE_AI_CREDITS_MONTHLY` (AI providers configured via web UI, stored in database)
- External Services: `FDC_API_KEY` (USDA Food Data Central API), `HCAPTCHA_SITEKEY`, `HCAPTCHA_SECRET`
- Feature Flags: `ENABLE_SIGNUP`, `ENABLE_METRICS`, `HOSTED`, `DISABLE_EXTERNAL_CONNECTORS`

**Format Configurations:**
- Python formatting: `pyproject.toml` (yapf, isort settings)
- Python linting: `.flake8` (max line length: 179)
- JavaScript formatting: `.prettierrc` (print width: 179, trailing comma: es5)
- TypeScript: `@tsconfig/node22` via `vue3/package.json`

**Build Configuration:**
- Django Vite integration in `recipes/settings.py` - Dev server on port 5173
- Vue build output: `cookbook/static/vue3/manifest.json`

## Platform Requirements

**Development:**
- Python 3.13
- PostgreSQL 12+ (or SQLite for development)
- Node.js 22
- Redis (optional, for caching)

**Production:**
- Python 3.13-alpine3.23 container
- PostgreSQL database (supported)
- Optional: Redis for distributed caching
- Optional: S3-compatible storage (AWS S3, MinIO, etc.)
- Optional: LDAP server for authentication
- Optional: SMTP server for email notifications

**Deployment:**
- Docker/Docker Compose (see `Dockerfile`)
- Kubernetes (k8s manifests in `docs/install/k8s/`)
- Gunicorn WSGI application server on port 8080
- Nginx reverse proxy (bundled in Docker image)

---

*Stack analysis: 2026-05-30*

# External Integrations

**Analysis Date:** 2026-05-30

## APIs & External Services

**Recipe Data:**
- USDA Food Data Central API - Nutrition information lookup
  - SDK/Client: Direct HTTP via requests library
  - Auth: `FDC_API_KEY` environment variable
  - Location: Integration methods in various helper modules

**Recipe Scraping:**
- Multiple recipe websites (via recipe-scrapers library v15.11.0)
  - Supported sites: 200+ recipe websites (AllRecipes, Food Network, etc.)
  - SDK/Client: `recipe-scrapers` Python package
  - Location: `cookbook/integration/` (multiple format importers)
  - HTTP Client: `requests` library with `requests-hardened` security wrapper

**YouTube Integration:**
- YouTube Video Information
  - SDK/Client: `pytubefix` v10.3.8
  - Purpose: Extract video metadata and information
  - Auth: Public API (no authentication required)

**ERP/Business Systems:**
- Frappe/ERPNext Integration
  - SDK/Client: `frappe-client` v0.1.0.dev0
  - Location: `cookbook/integration/frappe.py` (if exists)

**Social & Content Platforms:**
- Multiple social login providers (via django-allauth)
  - Supported: Google, GitHub, Microsoft, Facebook, Twitter, OpenID Connect
  - Configuration: `SOCIALACCOUNT_PROVIDERS` env var (JSON-formatted)
  - Auth: OAuth 2.0 tokens stored in allauth tables
  - SDK/Client: `requests-oauthlib` v2.0.0
  - Location: `cookbook/helper/social_adapter.py` (`TandoorSocialAccountAdapter`)

## Data Storage

**Databases:**
- PostgreSQL (primary)
  - Connection: `DATABASE_URL` or individual `POSTGRES_*` env vars
  - Client: `psycopg2-binary` v2.9.10
  - ORM: Django ORM
  - Pool size: `CONN_MAX_AGE` = 600s (production) or 60s (dev)
  - Fallback: SQLite3 supported for development

**File Storage:**
- S3-Compatible Storage (AWS S3, MinIO, DigitalOcean Spaces, etc.)
  - Client: `boto3` v1.41.5
  - Storage Backend: `cookbook.helper.CustomStorageClass.CachedS3Boto3Storage`
  - Configuration:
    - `S3_ACCESS_KEY` / `S3_SECRET_ACCESS_KEY` (credentials)
    - `S3_BUCKET_NAME` (bucket)
    - `S3_REGION_NAME` (region)
    - `S3_ENDPOINT_URL` (custom endpoint for MinIO/etc)
    - `S3_CUSTOM_DOMAIN` (CDN domain)
    - `S3_QUERYSTRING_AUTH` (presigned URL auth, default: true)
    - `S3_QUERYSTRING_EXPIRE` (URL expiry in seconds, default: 3600)
    - `S3_SIGNATURE_VERSION` (default: s3v4)
  - Fallback: Local filesystem storage at `MEDIA_ROOT` (default: `mediafiles/`)

**Caching:**
- Redis (optional, for distributed caching)
  - Connection: `REDIS_HOST`, `REDIS_PORT`, `REDIS_USERNAME`, `REDIS_PASSWORD`
  - Client: `redis` v7.1.0 with `hiredis` v3.3.0 (C parser)
  - Backend: `django.core.cache.backends.redis.RedisCache`
  - Default Fallback: In-memory cache (`django.core.cache.backends.locmem.LocMemCache`)
  - Databases: STATS database (ID 0)

**WebDAV/Nextcloud:**
- Nextcloud Cookbook Integration
  - Client: `webdavclient3` v3.14.6
  - Purpose: Import recipes from Nextcloud Cookbook
  - Location: `cookbook/integration/nextcloud_cookbook.py`
  - Import Formats: Support for Nextcloud recipe format

## Authentication & Identity

**Built-in Authentication:**
- Username/Password authentication (Django built-in)
- Email-based authentication (django-allauth)
- Email verification and confirmation (90-day expiry)

**OAuth2 / Social Login Providers:**
- Google - OAuth 2.0 social account
- GitHub - OAuth 2.0 social account
- Microsoft - OAuth 2.0 social account
- Facebook - OAuth 2.0 social account
- Twitter - OAuth 2.0 social account
- OpenID Connect - Generic OIDC provider support
- Configuration: JSON in `SOCIALACCOUNT_PROVIDERS` env var
  - Example structure: `{'google': {'APP': {...}}, 'github': {...}}`
  - Location: `recipes/settings.py` lines 272-275

**Enterprise Authentication:**
- LDAP Directory Integration
  - Client: `python-ldap` v3.4.5, `django-auth-ldap` v5.3.0
  - Configuration: `LDAP_AUTH` environment variable (bool)
  - Settings: `AUTH_LDAP_*` env vars
    - `AUTH_LDAP_SERVER_URI` - LDAP server address
    - `AUTH_LDAP_BIND_DN` / `AUTH_LDAP_BIND_PASSWORD` - Service account
    - `AUTH_LDAP_USER_SEARCH_BASE_DN` - User search base
    - `AUTH_LDAP_USER_SEARCH_FILTER_STR` - User lookup filter (default: `uid=%(user)s`)
    - `AUTH_LDAP_USER_ATTR_MAP` - Field mapping (first_name, last_name, email)
    - `AUTH_LDAP_TLS_CACERTFILE` - TLS CA certificate
    - `AUTH_LDAP_ALWAYS_UPDATE_USER` - Auto-sync on login
  - Location: `recipes/settings.py` lines 321-350

**SAML 2.0 Authentication:**
  - Client: `python3-saml` v1.16.0
  - Configuration: Available via environment settings
  - Purpose: Enterprise/federated identity support

**Reverse Proxy / Header-Based Auth:**
- Remote User Authentication
  - Configuration: `REMOTE_USER_AUTH` environment variable
  - Middleware: `recipes.middleware.CustomRemoteUser`
  - Use case: Integration with reverse proxies (nginx, Apache) that handle auth

**OAuth2 Authorization Server:**
- oauth2_provider 2.4.0 - Built-in OAuth2 provider
  - Scopes: `read`, `write`, `bookmarklet`, `mealplan`
  - Token auth for API clients
  - Client credentials flow support
  - Location: `recipes/settings.py` lines 386-388

**Multi-Factor Authentication:**
- django-allauth MFA support (installed)
- Configuration: Included in allauth extra (`django-allauth[mfa,socialaccount]`)

## Email & Notifications

**SMTP Email:**
- Standard SMTP server integration
  - Configuration:
    - `EMAIL_HOST` - SMTP server address (blank = disabled)
    - `EMAIL_PORT` - Port (default: 25)
    - `EMAIL_HOST_USER` - Username
    - `EMAIL_HOST_PASSWORD` - Password
    - `EMAIL_USE_TLS` / `EMAIL_USE_SSL` - Encryption type
    - `DEFAULT_FROM_EMAIL` - From address
  - Uses: User registration, password reset, email verification

## Bot & Webhook Integrations

**Telegram Bot:**
- Incoming webhook support for recipe sharing
  - Storage: TelegramBot model in `cookbook/models.py`
  - Fields: `webhook_token` (UUID per bot instance)
  - Endpoint: `/telegram/hook/{webhook_token}/`
  - Location: `cookbook/views/telegram.py`

**Home Assistant Integration:**
- Home Assistant Connector
  - Type: HomeAssistant
  - Configuration: `ConnectorConfig` model
  - Features: Shopping list sync to Home Assistant todo entities
  - Fields: `url`, `token`, `todo_entity`
  - Events: On shopping list entry created/updated/deleted
  - Location: `cookbook/connectors/homeassistant.py`

**External Content Connectors:**
- Generic connector framework
  - Configuration: `DISABLE_EXTERNAL_CONNECTORS` env var
  - Queue size: `EXTERNAL_CONNECTORS_QUEUE_SIZE` (default: 100)
  - Location: `cookbook/connectors/connector_manager.py`

## AI & Language Models

**LLM Provider Integration:**
- LiteLLM Proxy (v1.83.3) - Multi-provider abstraction
  - Supported providers: OpenAI, Anthropic Claude, Ollama, Hugging Face, Cohere, etc.
  - Configuration: Stored in `AiProvider` Django model (per-space)
  - Fields:
    - `name` - Provider display name
    - `api_key` - API key (encrypted in DB)
    - `model_name` - Model identifier (e.g., "gpt-4", "claude-3-opus")
    - `url` - Custom endpoint (for Ollama, self-hosted)
    - `log_credit_cost` - Enable cost tracking
  - Location: `cookbook/models.py` lines 401-420
  - API Calls: `cookbook/views/api.py` using `litellm.completion()`

**AI Functions:**
- File Import Enhancement - AI-powered recipe property extraction
- Food Properties - Nutritional information inference
- Recipe Properties - Ingredient parsing and standardization
- Step Sorting - Logical recipe step reordering
- Credit System: Monthly quota + optional balance-based overage
  - Monthly limit: `SPACE_AI_CREDITS_MONTHLY` (default: 10000)
  - Settings: `SPACE_AI_ENABLED` (default: true)
  - Location: `cookbook/helper/ai_helper.py`

**AI Logging:**
- `AiLog` model tracks all AI usage
  - Fields: `ai_provider`, `function`, `credit_cost`, `input_tokens`, `output_tokens`
  - Callback handler: `AiCallbackHandler` (LiteLLM CustomLogger)
  - Location: `cookbook/models.py` lines 422-448

## Monitoring & Observability

**Prometheus Metrics:**
- django-prometheus 2.4.1 - Metrics export
  - Endpoint: `/metrics` (if enabled)
  - Configuration: `ENABLE_METRICS` env var
  - Middleware: Auto-added when enabled
  - Location: `recipes/settings.py` lines 313-315

**Error Tracking:**
- No built-in error tracking service configured
- Console logging available (Django logging configured)
- Log level: `LOG_LEVEL` env var (default: WARNING)
  - Loggers: `recipes` and `django`

**Debug Toolbar:**
- django-debug-toolbar 6.2.0 (development only)
  - Activation: `DEBUG_TOOLBAR` env var
  - Location: `recipes/settings.py` lines 303-305

## Content Security

**Bot Prevention:**
- hCaptcha integration (Google reCAPTCHA alternative)
  - Configuration:
    - `HCAPTCHA_SITEKEY` - Public key
    - `HCAPTCHA_SECRET` - Secret key
  - Client: `django-hCaptcha` v0.2.0
  - Use case: Signup and sharing protection

**HTML Sanitization:**
- bleach 6.2.0 - User-generated content sanitization
  - Purpose: Prevent XSS attacks in recipe descriptions, comments
  - Location: Used in models/serializers where content is stored

**JWT Token Support:**
- pyjwt 2.12.1 - JWT token handling
  - Purpose: Token-based authentication for API clients

## Data Format Integrations

**Recipe Import Formats Supported:**
- Recipe Scrapers (200+ websites) - Web scraping
- Mealie 1.x / 2.x - JSON import
- Nextcloud Cookbook - WebDAV + JSON
- Chowdown - YAML files
- Gourmet - XML format
- CookTabak - Custom format
- Paprika - Zip export
- Cooklang - Plain text recipe format
- Saffron - Custom format
- Pepperplate - Zip export
- And 10+ more formats in `cookbook/integration/`

**Export Formats:**
- PDF export (disabled - pyppeteer removed)
- JSON/REST API - Primary export mechanism
- iCalendar format - Shopping list export

**iCalendar Support:**
- icalendar 7.7.3 - Shopping list sync to calendar apps
- Purpose: Calendar and reminder integration

## Sharing & Social Features

**Sharing Links:**
- Public sharing with token-based access
  - Abuse detection: `SHARING_ABUSE` env var
  - Rate limiting: `SHARING_LIMIT` (0 = unlimited)
- Rate limit tracking: `DRF_THROTTLE_RECIPE_URL_IMPORT` (default: 60/hour)

**Bookmarklet:**
- Browser bookmarklet for recipe clipping
  - Endpoint: `/api/bookmarklet-import`
  - CORS: Enabled for this endpoint only
  - Scope: `bookmarklet` OAuth2 scope

## Payment Processing

**Stripe Integration:**
- stripe 14.0.0 - Payment processing client
  - Use case: Hosted deployment plan payments
  - Configuration: Environment variables (not detailed in .env.template)
  - Location: Likely in view/serializer files handling billing

## Environment & Feature Configuration

**Core Feature Toggles:**
- AI: `SPACE_AI_ENABLED`, `SPACE_AI_CREDITS_MONTHLY`
- Signup: `ENABLE_SIGNUP` (default: false)
- Metrics: `ENABLE_METRICS` (default: false)
- External Connectors: `DISABLE_EXTERNAL_CONNECTORS` (default: false)

**Access Control:**
- Social login defaults: `SOCIAL_DEFAULT_ACCESS`, `SOCIAL_DEFAULT_GROUP`
- Email authentication: `SOCIALACCOUNT_EMAIL_AUTHENTICATION`
- Form hiding: `HIDE_LOGIN_FORM` (hide local login when using social/LDAP)

---

*Integration audit: 2026-05-30*

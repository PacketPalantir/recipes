# Codebase Structure

**Analysis Date:** 2026-05-30

## Directory Layout

```
/Users/ryan.shannon/github/recipes/
├── recipes/                    # Django project configuration
│   ├── settings.py             # All Django settings (27KB), env vars, plugins, auth
│   ├── urls.py                 # Root URL routing, admin, auth, i18n
│   ├── wsgi.py                 # WSGI application entrypoint
│   ├── middleware.py           # Custom middleware
│   ├── test_settings.py        # Test-specific settings overrides
│   └── locale/                 # Compiled translation files (40+ languages)
│
├── cookbook/                   # Main Django app (production code)
│   ├── models.py               # All data models (70KB, 35+ classes)
│   ├── serializer.py           # DRF serializers (97KB, 80+ classes)
│   ├── managers.py             # Custom QuerySet and Manager classes
│   ├── signals.py              # Django signal handlers for caching/search
│   ├── urls.py                 # API routing, ViewSet registration
│   ├── admin.py                # Django admin interface configuration
│   ├── forms.py                # Django forms (legacy views)
│   ├── apps.py                 # App configuration
│   │
│   ├── views/                  # Request handlers
│   │   ├── api.py              # 50+ API ViewSets (175KB) - CORE API LAYER
│   │   ├── views.py            # Template views (index, setup, invite)
│   │   ├── import_export.py    # Recipe import/export handlers
│   │   └── telegram.py         # Telegram bot integration
│   │
│   ├── helper/                 # Business logic modules (30 files, ~250KB)
│   │   ├── permission_helper.py       # Auth, scoping, role checks (22KB)
│   │   ├── recipe_search.py           # Text search, filtering (12KB)
│   │   ├── ingredient_parser.py       # Parse "2 tbsp salt" strings (14KB)
│   │   ├── shopping_helper.py         # Shopping list aggregation (9KB)
│   │   ├── unit_conversion_helper.py  # Unit normalization (7KB)
│   │   ├── recipe_url_import.py       # Web scraping recipe imports (18KB)
│   │   ├── open_data_importer.py      # OpenData format parsing (23KB)
│   │   ├── automation_helper.py       # Automation rules (11KB)
│   │   ├── ai_helper.py               # LiteLLM integration (2.8KB)
│   │   ├── image_processing.py        # Image compression/cleanup (4KB)
│   │   ├── property_helper.py         # Food properties/nutrition (5KB)
│   │   ├── food_availability_helper.py# Food availability logic (1.9KB)
│   │   ├── AllAuthCustomAdapter.py    # Auth backend customization (2.3KB)
│   │   ├── social_adapter.py          # Social auth provider mapping (4KB)
│   │   ├── HelperFunctions.py         # Utility functions (2KB)
│   │   ├── cache_helper.py            # Cache key constants (300B)
│   │   ├── CustomStorageClass.py      # S3/CloudFront storage (563B)
│   │   ├── drf_spectacular_hooks.py   # OpenAPI schema generation (4KB)
│   │   ├── template_helper.py         # Markdown/template rendering (6.8KB)
│   │   ├── scope_middleware.py        # Space scoping middleware (4KB)
│   │   ├── context_processors.py      # Template context (626B)
│   │   ├── cooklang_parser.py         # Cooklang format parser (11KB)
│   │   ├── mdx_urlize.py              # Markdown URL processing (852B)
│   │   ├── mdx_attributes.py          # Markdown attribute handling (852B)
│   │   ├── fdc_helper.py              # FDC nutrition API client (712B)
│   │   ├── permission_config.py       # Permission constants (187B)
│   │   └── batch_edit_helper.py       # Batch operations (1.1KB)
│   │
│   ├── integration/            # Recipe format parsers (28 files, ~280KB)
│   │   ├── integration.py      # Base class and import dispatcher (17KB)
│   │   ├── default.py          # Generic JSON/YAML parser (3.5KB)
│   │   ├── chowdown.py         # Chowdown format (10KB)
│   │   ├── cooklang.py         # Cooklang format (7.6KB)
│   │   ├── gourmet.py          # Gourmet format (8.6KB)
│   │   ├── mealie.py           # Mealie v2+ format (4.5KB)
│   │   ├── mealie1.py          # Mealie v1 format (20KB)
│   │   ├── nextcloud_cookbook.py      # Nextcloud Cookbook (8KB)
│   │   ├── paprika.py          # Paprika backup (4KB)
│   │   ├── recipesage.py       # RecipeSage format (5.6KB)
│   │   ├── openeats.py         # OpenEats format (5.9KB)
│   │   └── 18 other importers...
│   │
│   ├── provider/               # Storage backend abstraction (6 files)
│   │   ├── provider.py         # Base provider interface (739B)
│   │   ├── local.py            # Local filesystem storage (2.7KB)
│   │   ├── dropbox.py          # Dropbox integration (4.2KB)
│   │   └── nextcloud.py        # Nextcloud integration (4.3KB)
│   │
│   ├── connectors/             # External system integrations (3 files)
│   │   ├── connector.py        # Base connector interface (1.9KB)
│   │   ├── connector_manager.py # Connector dispatcher (8.9KB)
│   │   └── homeassistant.py    # Home Assistant integration (3.9KB)
│   │
│   ├── tests/                  # Unit/integration tests
│   │   ├── views/              # API endpoint tests
│   │   │   └── test_views_api.py
│   │   ├── models/             # Model tests
│   │   ├── other/              # Other tests (nested serializers, etc.)
│   │   ├── fixtures/           # Test data
│   │   └── __init__.py
│   │
│   ├── migrations/             # Database migrations (247 files)
│   │   └── 0001_initial.py through 0247_...py
│   │
│   ├── templates/              # Jinja2 templates (legacy views)
│   │   ├── frontend/tandoor.html        # Vue3 SPA host template
│   │   ├── search.html
│   │   ├── no_groups_info.html
│   │   └── ...
│   │
│   ├── templatetags/           # Custom Django template tags
│   │   ├── custom_tags.py      # Markdown, datetime filters
│   │   ├── theming_tags.py     # Theme/styling utilities
│   │   └── __init__.py
│   │
│   ├── static/                 # Static files (generated by Vite)
│   │   ├── vue3/               # Built Vue3 frontend (from ./vue3/)
│   │   ├── css/
│   │   ├── js/
│   │   └── ...
│   │
│   ├── management/             # Django management commands
│   │   └── commands/
│   │       ├── makemigrations
│   │       └── migrate
│   │
│   ├── fixtures/               # Seed data for development/testing
│   │
│   ├── locale/                 # Compiled translations (40+ languages)
│   │
│   └── __init__.py
│
├── vue3/                       # Vue3 TypeScript Frontend (SPA)
│   ├── src/
│   │   ├── apps/
│   │   │   └── tandoor/main.ts # Vue3 app entrypoint
│   │   │
│   │   ├── pages/              # Page-level components (23 .vue files)
│   │   │   ├── RecipeViewPage.vue      # Recipe detail view
│   │   │   ├── SearchPage.vue          # Recipe search/list (35KB)
│   │   │   ├── RecipeImportPage.vue    # Recipe import form (51KB)
│   │   │   ├── ModelListPage.vue       # Generic list view (16KB)
│   │   │   ├── ModelEditPage.vue       # Generic edit dialog (4.7KB)
│   │   │   ├── ModelDeletePage.vue     # Delete confirmation (18KB)
│   │   │   ├── ShoppingListPage.vue    # Shopping list UI
│   │   │   ├── MealPlanPage.vue        # Meal planning UI
│   │   │   ├── IngredientEditorPage.vue# Ingredient bulk editor (15KB)
│   │   │   ├── InventoryBookingPage.vue# Inventory management (20KB)
│   │   │   ├── PropertyEditorPage.vue  # Nutrition properties editor (18KB)
│   │   │   ├── DatabasePage.vue        # Household/Food/Keyword management (5KB)
│   │   │   ├── SettingsPage.vue        # User preferences
│   │   │   ├── StartPage.vue           # Welcome/dashboard (3.5KB)
│   │   │   ├── HouseholdPage.vue       # Household settings (4KB)
│   │   │   ├── BooksPage.vue           # Recipe books (2.7KB)
│   │   │   ├── BookViewPage.vue        # Book detail (6.9KB)
│   │   │   ├── PantryPage.vue          # Inventory summary (2.1KB)
│   │   │   └── 404Page.vue, HelpPage.vue, etc.
│   │   │
│   │   ├── components/         # Reusable UI components (100+ .vue files)
│   │   │   ├── buttons/        # Button variants
│   │   │   ├── dialogs/        # Modal dialogs (25+ types)
│   │   │   ├── display/        # Display components (40+ : recipe card, ingredient list, etc.)
│   │   │   ├── inputs/         # Form inputs (18 types)
│   │   │   ├── model_editors/  # Entity editor components (31 types)
│   │   │   ├── settings/       # Settings components (12 types)
│   │   │   └── tables/         # Data table components
│   │   │
│   │   ├── stores/             # Pinia state management (6 files)
│   │   │   ├── MealPlanStore.ts        # Meal plan state (5.6KB)
│   │   │   ├── ShoppingStore.ts        # Shopping list state (28KB)
│   │   │   ├── UserPreferenceStore.ts  # User preferences (10KB)
│   │   │   └── MessageStore.ts         # Toast notifications (7.6KB)
│   │   │
│   │   ├── composables/        # Reusable logic (5 files)
│   │   │   ├── useFileApi.ts           # File upload/download
│   │   │   ├── useModelEditorFunctions.ts # Generic CRUD operations (10KB)
│   │   │   ├── useDebouncedSearch.ts   # Debounced search (3.2KB)
│   │   │   ├── useNavigation.ts        # Router helpers (5KB)
│   │   │   └── useDjangoUrls.ts        # Django URL reverse (1.2KB)
│   │   │
│   │   ├── utils/              # Utility functions (9+ files)
│   │   │   ├── ApiClient.ts    # OpenAPI-generated client
│   │   │   ├── formatters.ts   # Number/date formatting
│   │   │   ├── validation.ts   # Form validation rules
│   │   │   └── ...
│   │   │
│   │   ├── openapi/            # Generated OpenAPI client (from swagger)
│   │   │   └── (auto-generated from openapi-generator)
│   │   │
│   │   ├── types/              # TypeScript types (9 files)
│   │   │   ├── Models.ts       # Generated from backend
│   │   │   ├── Plugins.ts
│   │   │   └── ...
│   │   │
│   │   ├── locales/            # i18n translations (40+ languages)
│   │   │   ├── en.yaml
│   │   │   ├── de.yaml
│   │   │   └── ...
│   │   │
│   │   ├── assets/             # Static assets (images, fonts)
│   │   │   ├── logos/
│   │   │   └── icons/
│   │   │
│   │   ├── service-worker.ts   # PWA service worker
│   │   ├── i18n.ts             # i18n configuration
│   │   ├── vuetify.ts          # Vuetify theme config
│   │   └── main.ts             # App initialization
│   │
│   ├── vite.config.ts          # Build configuration
│   ├── tsconfig.json           # TypeScript configuration
│   ├── package.json            # Dependencies (Vue3, Vuetify, Pinia, etc.)
│   └── yarn.lock               # Dependency lock file
│
├── docs/                       # MkDocs documentation
│   ├── index.md
│   ├── install/
│   ├── features/
│   └── ...
│
├── nginx/                      # Nginx configuration examples
│
├── .github/                    # GitHub Actions CI/CD workflows
│   └── workflows/
│
├── recipes/settings.py         # (see above - Django settings)
├── manage.py                   # Django management CLI entrypoint
├── requirements.txt            # Python dependencies
├── pyproject.toml              # Project metadata, tool config
├── pytest.ini                  # Pytest configuration
├── mkdocs.yml                  # MkDocs configuration
├── Dockerfile                  # Production Docker image
├── boot.sh                     # Docker entrypoint script
├── version.py                  # Version constant
└── .env.template               # Example environment variables
```

## Directory Purposes

**`recipes/`:**
- Purpose: Django project root configuration, settings, URL routing
- Contains: settings.py (27KB with all config), urls.py, wsgi.py, middleware
- Key files: `recipes/settings.py` (load all env vars, define INSTALLED_APPS, database, cache, plugins)

**`cookbook/`:**
- Purpose: Main Django application with all production code
- Contains: Models (data schema), Serializers (API I/O), ViewSets (API endpoints), Helpers (business logic)
- Critical: This is where 90% of business logic lives

**`cookbook/models.py`:**
- Purpose: Define all data entities (Recipe, Ingredient, User, etc.)
- Contains: 35+ model classes, many with custom managers and signals
- Key patterns: TreeModel for hierarchies, ScopedManager for multi-tenancy

**`cookbook/serializer.py`:**
- Purpose: Transform model data to/from JSON for API
- Contains: 80+ serializer classes, nested relationships, image handling
- Key patterns: WritableNestedModelSerializer for nested creates/updates, ExtendedRecipeMixin for computed fields

**`cookbook/views/api.py`:**
- Purpose: API endpoints using Django REST Framework ViewSets
- Contains: 50+ ViewSets with custom filtering, permissions, actions
- Critical: Main API interface, defines what frontend can do

**`cookbook/helper/`:**
- Purpose: Reusable business logic modules
- Contains: Recipe searching, ingredient parsing, shopping aggregation, AI integration, permissions
- Key patterns: Each file is focused module, imported by ViewSets/Views/Signals

**`cookbook/integration/`:**
- Purpose: Recipe format parsers for import feature
- Contains: 28 format handlers (Mealie, Chowdown, Paprika, etc.)
- Key patterns: Each module has consistent interface for parsing different formats

**`vue3/`:**
- Purpose: Frontend single-page application
- Contains: Vue3 components, Pinia stores, API client, routing
- Build output: Compiled to `cookbook/static/vue3/` by Vite

**`vue3/src/pages/`:**
- Purpose: Top-level page/route components
- Contains: 23 major pages (RecipeView, Search, Import, Settings, etc.)
- Key pattern: Page components import generic or specific sub-components

**`vue3/src/components/`:**
- Purpose: Reusable UI building blocks
- Contains: Buttons, dialogs, model editors, display components
- Organization: Grouped by type (inputs/, dialogs/, display/, model_editors/, etc.)

**`vue3/src/stores/`:**
- Purpose: Pinia global state management
- Contains: MealPlan, Shopping, UserPreference, Message stores
- Key pattern: Each store manages one domain, components read/write via store actions

## Key File Locations

**Entry Points:**
- `recipes/urls.py`: Root URL routing to admin, auth, API, plugins, catchall to cookbook
- `recipes/wsgi.py`: WSGI application entrypoint for production servers
- `cookbook/urls.py`: API route registration, ViewSet routing, OpenAPI schema
- `cookbook/views/views.py` index(): Renders Vue3 frontend host template
- `vue3/src/apps/tandoor/main.ts`: Vue3 app initialization

**Configuration:**
- `recipes/settings.py`: All Django settings (27KB), environment variables, middleware, installed apps
- `vue3/vite.config.ts`: Vite build configuration, asset paths, plugin setup
- `pyproject.toml`: Python project metadata, tool configs
- `.env.template`: Example environment variables

**Core Logic:**
- `cookbook/models.py`: Data schema (70KB)
- `cookbook/serializer.py`: API serialization (97KB)
- `cookbook/views/api.py`: API endpoints (175KB)
- `cookbook/manager.py`: Custom QuerySet methods
- `cookbook/helper/permission_helper.py`: Auth and scoping (22KB)
- `cookbook/helper/recipe_search.py`: Search filtering (12KB)

**Testing:**
- `cookbook/tests/`: Test suite directory
- `pytest.ini`: Pytest configuration
- `recipes/test_settings.py`: Test-specific Django settings overrides

## Naming Conventions

**Files:**
- `models.py`: Model definitions
- `serializer.py`: DRF serializers
- `views.py`: Function-based views
- `views/api.py`: ViewSet-based API endpoints
- `views/import_export.py`: Specialized import/export handlers
- `helper/[feature]_helper.py`: Business logic modules (e.g., recipe_search_helper.py)
- `integration/[format].py`: Recipe format parsers
- `urls.py`: URL patterns
- `tests.py` or `tests/`: Test files
- `signals.py`: Django signal handlers
- `managers.py`: Custom QuerySets and Managers

**Directories:**
- `views/`: Request handlers (API, web pages, imports)
- `helper/`: Business logic modules
- `integration/`: Recipe format parsers
- `provider/`: Storage backends
- `connectors/`: External integrations
- `migrations/`: Database schema versions
- `templates/`: Jinja2 templates
- `tests/`: Test suite
- `pages/`: Vue3 page components (top-level routes)
- `components/`: Vue3 reusable components
- `stores/`: Pinia state management
- `composables/`: Vue3 reusable logic hooks
- `openapi/`: Generated OpenAPI client

**Classes:**
- `ModelViewSet`: API endpoint for a model (e.g., RecipeViewSet)
- `Serializer`: API input/output schema (e.g., RecipeSerializer)
- `Manager`/`QuerySet`: Custom database query logic (e.g., RecipeQuerySet)
- `Model`: Data entity (e.g., Recipe model)
- `Helper`: Utility class for a feature area (e.g., RecipeSearch, IngredientParser)

**Functions:**
- `get_*()`: Retrieve a single object
- `list_*()`: Retrieve multiple objects
- `create_*()`: Create an object
- `update_*()`: Modify an object
- `delete_*()`: Remove an object
- `*_helper()`: Utility function in helper modules

## Where to Add New Code

**New Feature (e.g., Recipe Ratings):**
- Data model: Add model to `cookbook/models.py` (e.g., Rating)
- API: Add ViewSet to `cookbook/views/api.py` (e.g., RatingViewSet)
- Serializer: Add serializer to `cookbook/serializer.py` (e.g., RatingSerializer)
- Business logic: If complex, create `cookbook/helper/rating_helper.py`
- Frontend: Create page in `vue3/src/pages/RatingPage.vue` and components in `vue3/src/components/`
- Tests: Add `cookbook/tests/views/test_ratings.py` or `cookbook/tests/models/test_ratings.py`

**New Helper/Utility Module:**
- Create `cookbook/helper/[feature]_helper.py` with focused, reusable functions
- Import and use in ViewSets, Views, or Signal handlers
- Ensure functions are well-typed and documented

**New Vue3 Component:**
- Reusable: Place in `vue3/src/components/[category]/ComponentName.vue` (e.g., `components/display/RecipeCard.vue`)
- Page-specific: Place in parent page file or `components/` subdirectory
- Use TypeScript with full type hints
- Follow Vuetify component patterns and theming

**New Recipe Import Format:**
- Create `cookbook/integration/[format].py`
- Extend `RecipeExtension` base class from `integration.py`
- Implement `parse()` method to convert format to Recipe/Ingredient/Step objects
- Register in `IMPORTERS` dict in `integration.py`
- Test with sample files

**New Storage Provider:**
- Create `cookbook/provider/[service].py` (e.g., `azure.py`, `b2.py`)
- Extend `Provider` base class from `provider.py`
- Implement upload(), download(), delete() methods
- Update `recipes/settings.py` STORAGE_PROVIDER configuration

**New Search/Filter Feature:**
- Add QuerySet methods to `RecipeQuerySet` in `cookbook/managers.py`
- Add filter field parsing to `RecipeSearch` in `cookbook/helper/recipe_search.py`
- Expose via ViewSet `filter_fields` or custom `filter_queryset()` override in `cookbook/views/api.py`

## Special Directories

**`cookbook/migrations/`:**
- Purpose: Database schema version history
- Generated: Yes (automatically by `python manage.py makemigrations`)
- Committed: Yes (must be committed to git)
- How to: `python manage.py makemigrations cookbook && python manage.py migrate`

**`cookbook/static/vue3/`:**
- Purpose: Built frontend assets (output of Vue3 Vite build)
- Generated: Yes (by `cd vue3 && yarn build`)
- Committed: No (gitignored, regenerated on each build)
- How to rebuild: `cd vue3 && npm run build` (output goes to `cookbook/static/vue3/`)

**`cookbook/locale/`:**
- Purpose: Compiled translation files for i18n
- Generated: Yes (by `python make_compile_messages.py`)
- Committed: Yes (allows running without re-compiling)
- How to update: Extract strings with `makemessages`, translate in `.po` files, compile with `compilemessages`

**`docs/`:**
- Purpose: User and developer documentation (MkDocs)
- Generated: No (hand-written Markdown)
- Committed: Yes
- How to build: `mkdocs build` (generates static HTML in `site/`)

---

*Structure analysis: 2026-05-30*

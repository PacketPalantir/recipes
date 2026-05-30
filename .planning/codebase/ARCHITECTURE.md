<!-- refreshed: 2026-05-30 -->
# Architecture

**Analysis Date:** 2026-05-30

## System Overview

Tandoor is a full-stack recipe management application with a Python/Django backend API and a Vue3/TypeScript frontend. The system follows a monolithic architecture with clear separation between API and frontend layers.

```text
┌────────────────────────────────────────────────────────────────┐
│                    Vue3 Frontend (SPA)                          │
│  `vue3/` - TypeScript/Vue3 with Vuetify, Pinia stores          │
│  - Pages, Components, Stores, Composables, API client          │
└────────────────────────────────────────────────────────────────┘
         │
         │  REST API (OpenAPI/OpenAPI 3.0)
         │  json:api style with DRF ViewSets
         │
┌────────────────────────────────────────────────────────────────┐
│                  Django REST API Backend                         │
│  `recipes/` - Django project settings                           │
│  `cookbook/` - Main Django app with models, views, serializers  │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────────┬──────────────────┬──────────────────┐    │
│  │   API Layer      │   Business Layer │   Data Layer     │    │
│  │  (ViewSets)      │   (Helpers)      │   (Models/DB)    │    │
│  │ `views/api.py`   │ `helper/`        │ `models.py`      │    │
│  │ `serializer.py`  │ `managers.py`    │ PostgreSQL       │    │
│  │ `urls.py`        │ `signals.py`     │                  │    │
│  └──────────────────┴──────────────────┴──────────────────┘    │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Integration  │  │  Providers   │  │ Connectors   │          │
│  │ Importers    │  │ (Storage)    │  │ (External)   │          │
│  │ `integration/`│ `provider/`    │  │`connectors/` │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└────────────────────────────────────────────────────────────────┘
         │
         │  File Storage: Local/S3, Dropbox, Nextcloud
         │  Database: PostgreSQL (or SQLite for dev)
         │  Cache: Redis (optional, for logging/metrics)
         │
┌────────────────────────────────────────────────────────────────┐
│                    External Systems                              │
│ - AI Providers (LiteLLM integration)                             │
│ - Recipe Scrapers (web imports)                                 │
│ - FDC API (nutrition data)                                      │
│ - Telegram Bot integration                                      │
│ - Recipe import from other managers                             │
└────────────────────────────────────────────────────────────────┘
```

## Component Responsibilities

| Component | Responsibility | File |
|-----------|----------------|------|
| **API Routing** | HTTP route handling, authentication, rate throttling | `cookbook/urls.py`, `recipes/urls.py` |
| **ViewSets** | API endpoints (50+ resources), request/response handling, permissions | `cookbook/views/api.py` |
| **Serializers** | Request/response serialization, nested validation, data transformation | `cookbook/serializer.py` |
| **Models** | Data schema, validations, ORM queries, signals for side effects | `cookbook/models.py` |
| **Managers** | Complex query construction, search/filtering logic, annotations | `cookbook/managers.py` |
| **Permissions** | Authentication, authorization, space/household scoping, role-based access | `cookbook/helper/permission_helper.py` |
| **Business Logic** | Recipe imports, AI integration, shopping lists, meal planning | `cookbook/helper/` (30 modules) |
| **Integrations** | Recipe parsing from external formats, import/export | `cookbook/integration/` (28 importers) |
| **Storage Providers** | File persistence (local/S3/Dropbox/Nextcloud) | `cookbook/provider/` |
| **Frontend Pages** | UI layouts for major features | `vue3/src/pages/` (23 .vue files) |
| **Frontend Components** | Reusable UI elements, dialogs, editors | `vue3/src/components/` |
| **Frontend Stores** | Global state management (Pinia) | `vue3/src/stores/` |
| **Frontend Utilities** | API client, helpers, composables | `vue3/src/utils/`, `vue3/src/composables/` |

## Pattern Overview

**Overall:** Multi-app Django + REST API + SPA architecture with modular integration layer

**Key Characteristics:**
- **Multi-tenancy support** via `Space` and `Household` scoping
- **DRF ViewSet pattern** with extensive custom mixins and middleware
- **Async task processing** for imports, exports, and AI operations
- **Plugin system** for extensibility
- **Comprehensive permissions** system with scope-based filtering
- **Full-text search** via PostgreSQL (TrigramSimilarity, SearchVector)
- **Tree structures** using django-treebeard for hierarchical data (Food categories, Keywords)
- **Signal-based** cache invalidation and search indexing

## Layers

**API Layer** (`cookbook/views/api.py`):
- Purpose: Handle HTTP requests/responses, DRF ViewSet routing
- Location: `cookbook/views/api.py`
- Contains: 50+ ViewSet classes with CRUD endpoints, custom actions, filtering
- Depends on: Serializers, Models, Permissions, Helpers
- Used by: Vue3 frontend, external API consumers

**Serializer Layer** (`cookbook/serializer.py`):
- Purpose: Transform API input/output, validation, nested model handling
- Location: `cookbook/serializer.py` (97KB)
- Contains: 80+ serializer classes for all models
- Depends on: Models, Permissions, Image processing
- Used by: ViewSets for request/response transformation

**Model Layer** (`cookbook/models.py`):
- Purpose: Define data schema, relationships, validations, ORM queries
- Location: `cookbook/models.py` (70KB)
- Contains: 35+ model classes, managers, tree structures
- Depends on: Django ORM, treebeard, postgres contrib
- Used by: API, Managers, Serializers, Signals

**Manager Layer** (`cookbook/managers.py`):
- Purpose: Complex query building, filtering, text search, annotations
- Location: `cookbook/managers.py`
- Contains: QuerySet subclasses with chainable filtering methods
- Depends on: Models, Search configuration
- Used by: ViewSets for efficient data retrieval

**Helper Layer** (`cookbook/helper/`):
- Purpose: Business logic, integrations, external service calls
- Location: `cookbook/helper/` (30 files, ~250KB)
- Contains: Ingredient parsing, recipe searching, permission checking, AI calls, shopping list logic, unit conversion
- Depends on: Models, External APIs (LiteLLM, requests, recipe_scrapers)
- Used by: ViewSets, Views, Signal handlers, Management commands

**Integration Layer** (`cookbook/integration/`):
- Purpose: Recipe format parsing and conversion
- Location: `cookbook/integration/` (28 format handlers)
- Contains: Parsers for: Chowdown, Cooklang, Mealie, Nextcloud Cookbook, Paprika, Gourmet, etc.
- Depends on: Models, XML/JSON/YAML parsing libraries
- Used by: Recipe import endpoints, management commands

**Frontend Layer** (`vue3/`):
- Purpose: User interface, client-side state management, API communication
- Location: `vue3/src/`
- Contains: Pages (23), Components (100+), Stores (Pinia), Composables
- Depends on: Vue3, Vuetify, vue-router, Pinia, API client
- Used by: Browser clients

## Data Flow

### Primary Request Path (Recipe View/Edit)

1. **Frontend Request** → `vue3/src/pages/RecipeViewPage.vue` or `ModelEditPage.vue` (`vue3/src/pages/`)
2. **API Call** → Composable `useFileApi.ts` or `useModelEditorFunctions.ts` (`vue3/src/composables/`)
3. **REST Endpoint** → `RecipeViewSet` or related (`cookbook/views/api.py`)
4. **Serialization** → `RecipeSerializer` or nested serializers (`cookbook/serializer.py`)
5. **ORM Query** → `Recipe` model with custom manager methods (`cookbook/models.py`)
6. **Database** → PostgreSQL (or SQLite for dev)
7. **Response** → Serialized JSON back through ViewSet to frontend
8. **Frontend Store Update** → Pinia store (`vue3/src/stores/`) or local component state
9. **Component Re-render** → Vue3 reactivity updates UI

### Import Path (Recipe Import)

1. **User Input** → `RecipeImportPage.vue` (`vue3/src/pages/`)
2. **API Call** → `RecipeUrlImportView` or `RecipeImportViewSet` (`cookbook/views/api.py`)
3. **URL Scraping** → `recipe_url_import.py` helper via `recipe_scrapers` library
4. **Format Detection** → JSON-LD, microdata parsing
5. **Format-Specific Parsing** → Integration modules (`cookbook/integration/`) if user selects specific format
6. **Model Creation** → `Recipe`, `Ingredient`, `Step` creation via serializers
7. **Image Processing** → `image_processing.py` helper for thumbnail/compression
8. **Database Save** → Signals trigger search vector updates
9. **Response** → Recipe data + import log to frontend

### Search Path

1. **Frontend Search** → `SearchPage.vue` (`vue3/src/pages/`)
2. **Debounced API Call** → `useDebouncedSearch.ts` (`vue3/src/composables/`)
3. **RecipeViewSet.list()** → `cookbook/views/api.py`
4. **Query Building** → `RecipeSearch` helper (`cookbook/helper/recipe_search.py`)
5. **Database Query** → `recipe_search.py` applies filters (fulltext, trigram, icontains, etc.)
6. **Results Serialization** → `RecipeOverviewSerializer` or `RecipeFlatSerializer`
7. **Response** → Paginated results to frontend
8. **Frontend Rendering** → Results displayed in grid/list

### Shopping List Path

1. **Meal Plan Selection** → `ShoppingListPage.vue` or `MealPlanPage.vue` (`vue3/src/pages/`)
2. **Shopping Store Update** → `ShoppingStore.ts` (`vue3/src/stores/`)
3. **API Aggregation** → `ShoppingListViewSet` or `RecipeViewSet` + shopping endpoints (`cookbook/views/api.py`)
4. **Shopping List Logic** → `shopping_helper.py` calculates aggregated ingredients (`cookbook/helper/`)
5. **Unit Conversion** → `unit_conversion_helper.py` normalizes units (`cookbook/helper/`)
6. **Food Substitution** → Applies parent/child food substitution rules (`cookbook/models.py` Food model)
7. **Response** → Aggregated, normalized shopping list items
8. **Frontend Display** → Pinia store manages UI state for checkout/editing

**State Management:**
- **Frontend**: Pinia stores for MealPlan, Shopping, UserPreference, Messages (`vue3/src/stores/`)
- **Backend**: Per-request state via Django scopes (active space), Cache for expensive computations (Redis)
- **Persistence**: Database (PostgreSQL) for all persistent state

## Key Abstractions

**Space:**
- Purpose: Multi-tenancy boundary for recipes, users, permissions
- Examples: `cookbook/models.py` Space model, `cookbook/helper/permission_helper.py` space checks
- Pattern: All queries filtered by space, enforced via django-scopes, ViewSet permission classes

**Household:**
- Purpose: Sub-group within Space for shared shopping and meal planning (family members)
- Examples: `cookbook/models.py` Household model, `Household` field on UserSpace
- Pattern: Optional grouping within Space, affects shopping list visibility

**Food (Tree Structure):**
- Purpose: Hierarchical ingredient categories with inheritance of shopping/substitution rules
- Examples: `cookbook/models.py` Food model extends TreeModel
- Pattern: django-treebeard materialized path tree, children inherit parent properties

**Keyword (Tree Structure):**
- Purpose: Hierarchical tags for organizing recipes
- Examples: `cookbook/models.py` Keyword model extends TreeModel
- Pattern: Similar to Food, creates category hierarchy

**Recipe:**
- Purpose: Core entity representing a recipe with ingredients and steps
- Examples: `cookbook/models.py` Recipe model
- Pattern: Has many-to-many with Ingredient (via Ingredient model), one-to-many with Step

**Ingredient:**
- Purpose: Join model linking Recipe to Food with quantity/unit
- Examples: `cookbook/models.py` Ingredient model
- Pattern: Association object pattern with food, unit, amount fields

**ViewSet Custom Mixins:**
- Purpose: Reusable API functionality across endpoints
- Examples: `StandardFilterModelViewSet`, `FuzzyFilterMixin`, `MergeMixin`, `DeleteRelationMixing` (in `cookbook/views/api.py`)
- Pattern: DRF mixin classes adding filter_queryset, merge, cascading delete logic

**Integration Interface:**
- Purpose: Pluggable recipe format parsers
- Examples: 28 format handlers in `cookbook/integration/` (chowdown.py, mealie.py, cooklang.py, etc.)
- Pattern: Each module defines RecipeExtension class implementing parse() method

## Entry Points

**API Entry Point:**
- Location: `recipes/urls.py` and `cookbook/urls.py`
- Triggers: HTTP requests to `/api/` paths
- Responsibilities: Route to ViewSets, handle authentication (token/JWT), rate throttling via `LoggingMixin`

**Frontend Entry Point:**
- Location: `cookbook/views/views.py` index() function
- Triggers: HTTP GET requests to root path or `/recipe/...` patterns
- Responsibilities: Render `frontend/tandoor.html` template which loads Vue3 SPA

**Management Commands:**
- Location: `cookbook/management/commands/` (not explored in detail)
- Triggers: `python manage.py <command>`
- Responsibilities: Maintenance tasks (migrations, compilemessages, etc.)

**Signals (Background Triggering):**
- Location: `cookbook/signals.py`
- Triggers: Django post_save, pre_save, post_delete signals
- Responsibilities: Update search vectors, invalidate caches, apply food inheritance, create user preferences

**Plugin Entry Points:**
- Location: Configured in `recipes/settings.py` PLUGINS list
- Triggers: Application startup loads plugin URLs and API routers
- Responsibilities: Extend API with custom endpoints

## Architectural Constraints

- **Threading:** Single-threaded event loop (Django synchronous). Async tasks delegated to Celery (if configured) or Redis background workers
- **Global state:** `django-scopes` middleware injects active `Space` context into all queries; RequestScopeMiddleware (`cookbook/helper/scope_middleware.py`) enforces scope
- **Circular imports:** None known; well-structured module organization
- **Scope enforcement:** All model queries filtered by space via ScopedManager; `scopes_disabled()` context manager required for cross-space operations
- **Pagination:** DRF `PageNumberPagination` on ViewSets; frontend handles offset/limit in API calls
- **Rate limiting:** `AnonRateThrottle`, `UserRateThrottle` on specific endpoints (e.g., recipe import from URL)
- **Authentication:** AllAuth + OAuth2 integration; token/JWT auth for API clients
- **Database constraints:** PostgreSQL assumed for search features; SQLite fallback in tests

## Anti-Patterns

### Monolithic API File

**What happens:** All 50+ ViewSets defined in single `cookbook/views/api.py` file (175KB)
**Why it's wrong:** Hard to navigate, no logical grouping, difficult to isolate changes
**Do this instead:** Split into `views/api/recipes.py`, `views/api/ingredients.py`, etc. with shared mixins in `views/api/mixins.py`

### Nested Serializer Bloat

**What happens:** Many serializers have 50+ fields with deeply nested relationships (e.g., RecipeSerializer with full Ingredient/Step expansion)
**Why it's wrong:** Slow queries with N+1 problems, oversized payloads, inflexible API
**Do this instead:** Create slim list serializers (RecipeListSerializer, RecipeOverviewSerializer) and full detail serializers; use query_params to control expansion

### Missing Prefetch/Select Related

**What happens:** Some ViewSets fetch models without `prefetch_related()` for many-to-many fields (e.g., Recipe.keywords, Recipe.categories)
**Why it's wrong:** N+1 queries, slow list endpoints
**Do this instead:** Override `get_queryset()` to add prefetch_related systematically

### Untyped Helper Functions

**What happens:** Many helper modules in `cookbook/helper/` use loose type hints or none at all
**Why it's wrong:** IDE autocomplete fails, refactoring risky, runtime errors
**Do this instead:** Use `from typing import` and add type hints to all helper function signatures

## Error Handling

**Strategy:** Try-except with logging, DRF exceptions for API errors, Django messages for UI

**Patterns:**
- **API Errors:** Raise `rest_framework.exceptions.APIException` subclasses (ValidationError, PermissionDenied, NotFound)
- **Validation:** `django.core.exceptions.ValidationError` in model validators, caught by serializers
- **Permissions:** `rest_framework.exceptions.PermissionDenied` or `django.core.exceptions.PermissionDenied`
- **External API failures:** Try-except in helpers, return None/empty list, log warning
- **Logging:** `import logging; logger = logging.getLogger(__name__)` with LOG_LEVEL from settings

## Cross-Cutting Concerns

**Logging:** 
- Python logging via `logging` module (configured in `recipes/settings.py`)
- ViewSet logging via `LoggingMixin` which logs request counts to Redis (if available)
- Application-level logging in helpers

**Validation:** 
- Django model validators on fields
- Serializer field validators (min_length, regex, etc.)
- Serializer.validate_* methods for cross-field validation
- Custom validation in helpers (e.g., ingredient_parser.py)

**Authentication:** 
- AllAuth for social login and auth backend
- DRF Token Auth for API clients (`CustomAuthToken` in api.py)
- OAuth2 provider support via oauth2_provider
- `CustomTokenHasScope` and `CustomTokenHasReadWriteScope` permission classes

**Caching:**
- Django cache framework (default, Redis if configured)
- `django.views.decorators.cache.cache_page()` on view functions
- Manual cache invalidation in signals (see `signals.py`)
- `CacheHelper` in helper modules for consistent cache key naming

---

*Architecture analysis: 2026-05-30*

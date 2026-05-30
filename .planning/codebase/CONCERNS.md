# Codebase Concerns

**Analysis Date:** 2026-05-30

## Tech Debt

**Deprecated DateTimeFields on Keyword and Unit Models:**
- Issue: `created_at` and `updated_at` fields marked for deprecation but still actively used
- Files: `cookbook/models.py` (lines 728-729)
- Impact: Schema still maintains these redundant fields; refactoring needed to remove safely
- Fix approach: Create migration to remove deprecated fields, update any dependent code

**Deferred Circular Import on Recipe Model:**
- Issue: `RecipeQuerySet` imported at bottom of file (line 1082) to avoid circular dependency
- Files: `cookbook/models.py` (line 1082)
- Impact: Non-standard import location makes codebase harder to navigate; affects maintainability
- Fix approach: Refactor model/manager separation to allow clean imports or use string references in queryset definition

**Circular Serializer References:**
- Issue: `StepRecipeSerializer` cannot be properly nested due to circular reference with `RecipeSerializer`
- Files: `cookbook/serializer.py` (lines 1072-1078)
- Impact: Workaround detection code prevents infinite recursion; adds complexity to serialization logic
- Fix approach: Refactor serializer hierarchy or use lazy serializer references

**Read-Only Fields vs API Client Generation Conflict:**
- Issue: `RecipeOverviewSerializer` read-only fields prevent proper TypeScript API client generation for JSON serialization
- Files: `cookbook/serializer.py` (lines 1182-1189)
- Impact: Generated API clients miss critical JSON serialization methods; developers must use incomplete generated code
- Fix approach: Create separate serializers or implement custom schema to generate both read/write variants

**Late Circular Import in Template Tags:**
- Issue: `UserPreferenceSerializer` imported inside function to avoid circular imports
- Files: `cookbook/templatetags/custom_tags.py` (line 199)
- Impact: Performance overhead on every template tag execution; reduces code clarity
- Fix approach: Restructure serializers to allow top-level imports

**Async Event Loop Management:**
- Issue: Connector manager manually creates and manages asyncio event loops in Django (lines 111-172)
- Files: `cookbook/connectors/connector_manager.py`
- Impact: Manual event loop creation can cause issues with async context; not compatible with async Django views
- Fix approach: Use `asyncio.run()` or async-first patterns; consider celery for async work in Django

## Known Bugs

**Open Data Food Import Name Collision Handling (#3030):**
- Symptoms: IntegrityError when importing translated food names that collide with existing space-specific foods
- Files: `cookbook/tests/other/test_open_data_importer.py` (lines 176, 183)
- Trigger: Import open data in new locale where translated name matches user-created food name
- Workaround: Manually rename conflicting user foods before re-importing
- Fix approach: Implement graceful name deduplication in bulk_update during import

**Open Data Food Update Inconsistency (#2972):**
- Symptoms: Only `name` and `open_data_slug` fields updated during import; other fields never refreshed
- Files: `cookbook/helper/open_data_importer.py`
- Trigger: Re-import open data with `update_existing=True` expecting full food record refresh
- Impact: `plural_name`, `supermarket_category_id`, `fdc_id` remain stale
- Workaround: Manually update fields after import
- Fix approach: Expand `field_list` in `import_food()` to include all relevant fields

**Open Data French Import Language Persistence (#4231):**
- Symptoms: When importing French data over existing English open data with `update_existing=False`, names stay English
- Files: `cookbook/tests/other/test_open_data_importer.py` (lines 106-109)
- Trigger: Multiple locale imports with inconsistent update_existing flag
- Workaround: Use `update_existing=True` on subsequent imports
- Fix approach: Clarify import semantics or auto-select update flag based on existing data

## Security Considerations

**API Token Stored in Plaintext in Bookmarklet:**
- Risk: Authentication tokens visible in browser localStorage and bookmarklet JavaScript
- Files: `cookbook/templatetags/custom_tags.py` (lines 178-189)
- Current mitigation: None beyond standard HTTP/HTTPS
- Recommendations: Consider token-based session limits, implement refresh tokens, add warnings in documentation about bookmarklet security

**Bare Exception Catch in Redis Logging:**
- Risk: All exceptions silently suppressed in request logging middleware; masks real errors
- Files: `cookbook/views/api.py` (lines 174-175)
- Current mitigation: Redis failure doesn't break API responses (acceptable)
- Recommendations: Log exception details, distinguish between connection errors and application errors

**Default CORS Settings Too Permissive:**
- Risk: `CORS_ALLOW_ALL_ORIGINS` defaults to `True` in settings
- Files: `recipes/settings.py` (lines 128-132)
- Current mitigation: Deprecated env var handling provides migration path
- Recommendations: Change default to `False`, require explicit CORS origins in production

**Insecure Default Secret Key:**
- Risk: `SECRET_KEY` defaults to `'INSECURE_STANDARD_KEY_SET_IN_ENV'` if env var not set
- Files: `recipes/settings.py` (line 49)
- Current mitigation: Documentation may warn about this
- Recommendations: Use a generated random key as default or fail fast if SECRET_KEY not configured

## Performance Bottlenecks

**N+1 Query Problem on Recipe Property Calculation (#4356):**
- Problem: `RecipeSerializer.get_food_properties()` triggers expensive computation for every recipe, causing N+1 queries
- Files: `cookbook/serializer.py` (lines 1207-1213)
- Cause: `FoodPropertyHelper.calculate_recipe_properties()` queries database without prefetch optimization
- Current workaround: Skip computation on CREATE action; returns empty dict
- Improvement path: Cache computed properties, use select_related/prefetch_related for related objects, consider denormalization

**Synchronous External API Calls Blocking Requests:**
- Problem: Recipe URL imports and image downloads block request processing
- Files: `cookbook/helper/recipe_url_import.py` (line 529)
- Cause: `safe_request()` and `scrape_html()` make synchronous HTTP calls
- Improvement path: Move to Celery tasks, implement request timeout limits, add caching layer

**Large API Views with Monolithic Method Definitions:**
- Problem: `cookbook/views/api.py` is 3407 lines; single file handles all API endpoints
- Files: `cookbook/views/api.py`
- Cause: No modular endpoint separation; all business logic in one file
- Impact: Slow code navigation, difficult to identify query optimization opportunities
- Improvement path: Split into multiple viewset files by domain (recipes/, foods/, units/)

**Food Tree Traversal Without Caching:**
- Problem: `Food.get_children()`, `Food.get_parent()`, inheritance lookups trigger database queries
- Files: `cookbook/models.py` (lines 774-839)
- Impact: Food inheritance updates (line 109-119) iterate children without select_related
- Improvement path: Cache tree structure, use bulk queries for inheritance updates

**Unoptimized Image Processing:**
- Problem: Image verification and format detection happen sequentially without error batching
- Files: `cookbook/helper/image_processing.py` (lines 102-131)
- Cause: Multiple `Image.open()` calls on same object
- Improvement path: Single image load with format detection, implement image queue for batch processing

## Fragile Areas

**Food Inheritance via Signals:**
- Files: `cookbook/models.py` (lines 774-839), `cookbook/signals.py` (lines 81-120)
- Why fragile: Relies on post_save signal to propagate inheritance; raw SQL updates bypass signals
- Safe modification: Only use `.save()` on Food objects during inheritance changes; never use `.update()`
- Test coverage: Some signal tests exist but inheritance edge cases may not be covered
- Known issue: Comment at line 780 warns developers about this requirement

**Connector Manager Event Loop:**
- Files: `cookbook/connectors/connector_manager.py` (lines 111-172)
- Why fragile: Manual event loop creation/cleanup; not compatible with async Django; can cause "event loop already running" errors
- Safe modification: Wrap connector calls in try/finally to ensure cleanup; test with async views
- Test coverage: Limited async testing; connector behavior under load untested

**Migrations with atomic=False:**
- Files: `cookbook/migrations/0056_auto_20200625_2118.py`, `cookbook/migrations/0058_auto_20200625_2128.py`
- Why fragile: Large data migrations without atomic transactions; partial failures could leave inconsistent state
- Safe modification: Never interrupt or restart these migrations mid-execution; test recovery procedures
- Impact: If migration partially fails, manual database cleanup may be required

**Permission Caching with Fixed TTL:**
- Files: `cookbook/helper/permission_helper.py` (lines 51-66)
- Why fragile: 10-second cache timeout on permissions; group changes visible only after cache expires
- Safe modification: Clear cache on group/user changes; consider using signals to invalidate cache
- Improvements: Implement cache invalidation on UserSpace/Group updates

**Bare Exception Handlers Throughout API Views:**
- Files: `cookbook/views/api.py` (multiple try/except blocks)
- Why fragile: Broad exception catches hide bugs and make debugging difficult
- Safe modification: Catch specific exceptions; log details when catching broad exceptions
- Test coverage: Exception paths may not be tested; edge cases could fail silently

## Scaling Limits

**Redis Dependency for Analytics:**
- Current capacity: Single Redis instance tracks all request statistics
- Limit: Redis connection failures degrade analytics but don't break API (acceptable)
- Scaling path: Implement Circuit Breaker pattern, use separate Redis for stats vs cache, implement local fallback metrics

**Database Query Load on Recipe Search:**
- Problem: Complex recipe search with trigram/unaccent queries on large datasets
- Limit: Performance degrades with >100k recipes per space
- Scaling path: Implement Elasticsearch/PostgreSQL full-text search index, cache search results, implement query pagination limits

**Food Hierarchy Tree Operations:**
- Problem: Food model uses tree structure for categories; tree operations don't scale well
- Limit: Moving nodes with many descendants (>1000) is slow
- Scaling path: Implement materialized path caching, consider denormalization to flat structure, add query optimization

**Synchronous File Processing:**
- Problem: ZIP imports and image uploads processed synchronously
- Limit: File processing blocks requests; ZIP limits enforced (10MB file, 500MB total, 2000 files)
- Scaling path: Implement Celery task queue, process files asynchronously, stream uploads

## Dependencies at Risk

**django-treebeard for Food Hierarchy:**
- Risk: Tree operations can fail with PathOverflow on deeply nested categories
- Impact: Food categorization breaks when nesting exceeds PostgreSQL path string limits
- Migration plan: Consider alternative tree libraries or implement flat category structure with relationship table

**API Client Generation from Schema:**
- Risk: Circular serializer references prevent proper TypeScript client generation
- Impact: Generated API clients miss methods; developers must write manual client code
- Migration plan: Refactor serializers for clean separation of concerns, consider OpenAPI-native client generation tools

**LiteLLM for AI Features:**
- Risk: External dependency with multiple provider fallbacks; timeout handling not robust
- Impact: AI requests can timeout or fail silently
- Migration plan: Implement request queuing, add retry logic with exponential backoff, monitor provider health

## Missing Critical Features

**Feature Gap: Async Request Handling**
- Problem: No async views; all request processing is synchronous
- Blocks: Real-time features, WebSocket support, streaming uploads
- Priority: Medium - Not blocking current functionality but limits scalability

**Feature Gap: Job Queue for Long Operations**
- Problem: Import/export operations block requests
- Blocks: Large file processing, batch operations, scheduled tasks
- Priority: High - Impacts user experience on large recipe imports

**Feature Gap: Cache Invalidation Strategy**
- Problem: Limited cache invalidation; relies on TTLs
- Blocks: Permission updates visibility, preference changes propagation
- Priority: Medium - Group changes take up to 10 seconds to propagate

## Test Coverage Gaps

**Untested Area: Signal Recursion with Food Inheritance**
- What's not tested: Complex inheritance scenarios (multi-level inheritance, circular references, bulk operations)
- Files: `cookbook/models.py` (line 774), `cookbook/signals.py` (line 81)
- Risk: Inheritance updates could create infinite loops or corrupt data
- Priority: High - Core functionality affecting data integrity

**Untested Area: API Error Responses**
- What's not tested: Broad exception catch blocks in views (bare except clauses)
- Files: `cookbook/views/api.py` (line 174), multiple other try/except blocks
- Risk: Edge case errors may not be properly formatted for API consumers
- Priority: Medium - Affects API stability and error debugging

**Untested Area: Connector Async Behavior**
- What's not tested: Event loop creation/cleanup under concurrent requests
- Files: `cookbook/connectors/connector_manager.py`
- Risk: Race conditions on event loop lifecycle; failures under load
- Priority: High - Connector feature reliability

**Untested Area: File Upload Security**
- What's not tested: File type validation bypasses, malicious file uploads
- Files: `cookbook/helper/image_processing.py` (line 63)
- Risk: CSS and document uploads could enable code injection or data exfiltration
- Priority: High - Security vulnerability

**Untested Area: Permission Cache Edge Cases**
- What's not tested: Cache invalidation on group changes, rapid permission updates
- Files: `cookbook/helper/permission_helper.py` (line 51)
- Risk: Stale permissions, incorrect access control
- Priority: High - Security critical

---

*Concerns audit: 2026-05-30*

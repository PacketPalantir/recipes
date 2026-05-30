# Testing Patterns

**Analysis Date:** 2026-05-30

## Test Framework

**Runner:**
- `pytest` - Python testing framework
- Config: `pytest.ini` at project root

**Assertion Library:**
- `pytest` built-in assertions

**Run Commands:**
```bash
pytest                                              # Run all tests
pytest -n auto                                      # Run tests in parallel with xdist
pytest -n auto --cov=.                              # Run with coverage
pytest --cov=. --cov-report=html                    # HTML coverage report
pytest --html=docs/reports/tests/tests.html         # HTML test report
```

**pytest.ini Configuration:**
```ini
[pytest]
DJANGO_SETTINGS_MODULE = recipes.test_settings
testpaths = cookbook/tests
python_files = tests.py test_*.py *_tests.py
addopts = -n auto --cov=. --cov-report=html:docs/reports/coverage --cov-report=xml:docs/reports/coverage/coverage.xml --junitxml=docs/reports/tests/pytest.xml --html=docs/reports/tests/tests.html
```

## Test File Organization

**Location:**
- Co-located tests: `cookbook/tests/` directory mirrors source structure
- Test subdirectories: `api/` (API endpoint tests), `other/` (unit tests), `views/` (view tests), `resources/` (test resources), `factories/` (test factories), `docs/` (documentation)

**Naming:**
- Files: `test_*.py` pattern
- Examples: `test_ingredient_parser.py`, `test_api_cook_log.py`, `test_recipe_search_filters.py`

**Structure:**
```
cookbook/tests/
├── __init__.py
├── conftest.py                    # Main pytest fixtures
├── api/
│   ├── __init__.py
│   ├── test_api_cook_log.py
│   ├── test_api_food.py
│   ├── test_api_space.py
│   └── ... (more API tests)
├── other/
│   ├── conftest.py               # Search-specific fixtures
│   ├── test_ingredient_parser.py
│   ├── test_recipe_search_*.py
│   └── ... (more unit tests)
├── views/
│   ├── test_views.py
│   └── ... (more view tests)
├── factories/
│   └── __init__.py               # All factories defined here
├── resources/
│   └── ... (test data files)
└── docs/
    └── ... (test documentation)
```

## Test Structure

**Suite Organization:**
```python
import pytest
from django.contrib import auth
from django.urls import reverse

LIST_URL = 'api:cooklog-list'
DETAIL_URL = 'api:cooklog-detail'

@pytest.fixture()
def obj_1(space_1, u1_s1, recipe_1_s1):
    return CookLog.objects.create(recipe=recipe_1_s1, created_by=auth.get_user(u1_s1), space=space_1)

@pytest.mark.parametrize("arg", [
    ['a_u', 403],
    ['g1_s1', 403],
    ['u1_s1', 200],
])
def test_list_permission(arg, request):
    c = request.getfixturevalue(arg[0])
    assert c.get(reverse(LIST_URL)).status_code == arg[1]
```

**Patterns:**

1. **Parametrized Tests:** Use `@pytest.mark.parametrize()` to test multiple scenarios with different inputs
   - Format: Test name + list of [fixture_or_value, expected_result]
   - Access fixtures dynamically via `request.getfixturevalue()`

2. **Fixture Setup:** Fixtures defined with `@pytest.fixture()` decorator
   - Fixtures can depend on other fixtures
   - Fixtures follow naming convention: `{object}_{relationship}` or simple names
   - Special fixtures: `space_1`, `space_2` for test spaces; `u1_s1`, `a1_s1`, `g1_s1` for users

3. **Database Fixtures:** Auto-use fixture enables database access
   - `enable_db_access_for_all_tests` fixture activates DB in `conftest.py`
   - Django scopes disabled in fixtures via pytest hook to allow cross-space queries

4. **Validation:** Use assertions to verify expected outcomes
   - HTTP status codes: `assert r.status_code == 200`
   - Response content: `assert response['recipe'] == recipe_1_s1.id`
   - Count assertions: `assert json.loads(u1_s1.get(reverse(LIST_URL)).content)['count'] == 2`

## Mocking

**Framework:** `factory_boy` with `pytest-factoryboy` plugin

**Patterns:**
```python
from pytest_factoryboy import register, LazyFixture

@register
class SpaceFactory(factory.django.DjangoModelFactory):
    name = factory.LazyAttribute(lambda x: faker.word())
    
    @classmethod
    def _create(cls, model_class, **kwargs):
        with scopes_disabled():
            return super()._create(model_class, **kwargs)
    
    class Meta:
        model = 'cookbook.Space'

@register
class UserFactory(factory.django.DjangoModelFactory):
    username = factory.LazyAttribute(lambda x: f'{faker.simple_profile()["username"]}_{faker.uuid4()[:8]}')
    space = factory.SubFactory(SpaceFactory)
    
    @factory.post_generation
    def groups(self, create, extracted, **kwargs):
        if not create:
            return
        if extracted:
            us = UserSpace.objects.create(space=self.space, user=self, active=True)
            us.groups.add(Group.objects.get(name=extracted))
    
    class Meta:
        model = User
        django_get_or_create = ('username',)
        skip_postgeneration_save = True
```

**Factory Features:**
- `@register` decorator makes factory available as pytest fixture
- `factory.LazyAttribute()` generates values dynamically
- `factory.SubFactory()` creates related objects
- `@factory.post_generation` for M2M relationships and complex setup
- `django_get_or_create` prevents duplicate objects
- `skip_postgeneration_save = True` avoids extra DB calls

**What to Mock:**
- External API calls (integration points)
- Time-dependent logic (use freezegun or similar)
- File operations and storage
- Email sending

**What NOT to Mock:**
- Database models (use real factories instead)
- Django ORM relationships
- Permission and authentication checks
- Business logic core operations

## Fixtures and Factories

**Test Data:**

Base fixture example - `conftest.py`:
```python
def get_random_recipe(space_1, u1_s1):
    r = Recipe.objects.create(
        name=str(uuid.uuid4()),
        waiting_time=20,
        working_time=20,
        servings=4,
        created_by=auth.get_user(u1_s1),
        space=space_1,
        internal=True,
    )
    # Add steps and ingredients...
    return r

@pytest.fixture
def recipe_1_s1(space_1, u1_s1):
    return get_random_recipe(space_1, u1_s1)
```

Factory example - `cookbook/tests/factories/__init__.py`:
```python
@register
class FoodFactory(factory.django.DjangoModelFactory):
    name = factory.LazyAttribute(lambda x: faker.sentence(nb_words=10)[:128])
    space = factory.SubFactory(SpaceFactory)
    
    class Params:
        has_category = False
        has_recipe = False
    
    class Meta:
        model = 'cookbook.Food'
        django_get_or_create = ('name', 'plural_name', 'path', 'space',)
```

**Location:**
- Factories centralized in: `cookbook/tests/factories/__init__.py`
- Fixture helpers in: `cookbook/tests/conftest.py` (main), `cookbook/tests/other/conftest.py` (search-specific)

**Search Test Fixtures - `other/conftest.py`:**
```python
@dataclass
class SearchScenario:
    """Container for search test data."""
    recipes: list
    obj1: object = None
    obj2: object = None
    background: list = field(default_factory=list)
    dates: dict = field(default_factory=dict)

@pytest.fixture
def search_recipes(space_1):
    """Create 3 test recipes + 10 background recipes."""
    r1, r2, r3 = [_make_recipe_with_step(space_1) for _ in range(3)]
    bg = RecipeFactory.create_batch(10, space=space_1, steps__count=0, keywords__count=0)
    return SearchScenario(recipes=[r1, r2, r3], background=bg)

@pytest.fixture
def with_foods(search_recipes, space_1):
    """Attach foods: r1 has food1, r2 has food2, r3 has both."""
    food1 = FoodFactory.create(space=space_1)
    food2 = FoodFactory.create(space=space_1)
    # ... attach to recipes ...
    return search_recipes
```

## Coverage

**Requirements:** Coverage configured but may not be strictly enforced

**Coverage Config - `.coveragerc`:**
```ini
[run]
omit =
  */apps.py,
  */migrations/*,
  */settings*,
  */test*,
  */tests/*,
  *urls.py,
  */wsgi*,
  manage.py,
  *__init__*
```

**View Coverage:**
```bash
pytest --cov=. --cov-report=html:docs/reports/coverage
# Open docs/reports/coverage/index.html in browser
```

## Test Types

**Unit Tests:**
- Scope: Individual functions, parsers, helper utilities
- Location: `cookbook/tests/other/test_*.py`
- Examples: `test_ingredient_parser.py`, `test_permission_helper.py`, `test_unit_conversion.py`
- Approach: Direct function calls with parametrized test cases
- Example from `test_ingredient_parser.py`:
```python
@pytest.mark.parametrize("arg", [True, False])
def test_ingredient_parser(arg, u1_s1):
    expectations = {
        "2¼ l Wasser": (2.25, "l", "Wasser", ""),
        "3¼l Wasser": (3.25, "l", "Wasser", ""),
        # ... many test cases ...
    }
    user = auth.get_user(u1_s1)
    space = user.userspace_set.first().space
    # ... test parsing logic ...
```

**Integration Tests:**
- Scope: API endpoints, database interactions, multi-component workflows
- Location: `cookbook/tests/api/test_api_*.py`, `cookbook/tests/views/`
- Examples: `test_api_cook_log.py`, `test_api_food.py`, `test_api_space.py`
- Approach: Full HTTP requests via Django test client
- Example from `test_api_cook_log.py`:
```python
def test_update(arg, request, obj_1):
    c = request.getfixturevalue(arg[0])
    r = c.patch(
        reverse(DETAIL_URL, args={obj_1.id}),
        {'servings': 2},
        content_type='application/json'
    )
    response = json.loads(r.content)
    assert r.status_code == arg[1]
    if r.status_code == 200:
        assert response['servings'] == 2
```

**E2E Tests:**
- Framework: Not actively used; integration tests serve this purpose
- Would require browser automation (Selenium, Playwright, Cypress)

## Common Patterns

**Async Testing:**
- Django async views not heavily used in codebase
- `asyncio_default_fixture_loop_scope = fixture` configured in pytest.ini for async support

**Error Testing:**
- Test both success and failure cases via parametrization
- Verify error messages and status codes
- Example:
```python
@pytest.mark.parametrize("arg", [
    ['a_u', 403],      # unauthorized
    ['g1_s1', 403],    # forbidden
    ['u1_s1', 200],    # success
])
def test_list_permission(arg, request):
    c = request.getfixturevalue(arg[0])
    assert c.get(reverse(LIST_URL)).status_code == arg[1]
```

**Space and Permission Testing:**
- Tests verify space isolation: same object in different spaces not visible to other space users
- Example from `test_api_cook_log.py`:
```python
def test_list_space(obj_1, obj_2, u1_s1, u1_s2, space_2):
    assert json.loads(u1_s1.get(reverse(LIST_URL)).content)['count'] == 2
    assert json.loads(u1_s2.get(reverse(LIST_URL)).content)['count'] == 0
    
    obj_1.space = space_2
    obj_1.save()
    
    assert json.loads(u1_s1.get(reverse(LIST_URL)).content)['count'] == 1
    assert json.loads(u1_s2.get(reverse(LIST_URL)).content)['count'] == 1
```

**Django Scope Handling:**
- `@django_scopes.scopes_disabled()` context manager disables space filtering in fixtures
- Fixtures automatically run with scopes disabled via pytest hook
- Example:
```python
@pytest.hookimpl(hookwrapper=True)
def pytest_fixture_setup(fixturedef, request):
    if inspect.isgeneratorfunction(fixturedef.func):
        yield
    else:
        with scopes_disabled():
            yield
```

**Cache Clearing:**
- Cache automatically cleared before each test
- `cache.clear()` in `enable_db_access_for_all_tests` fixture
- Prevents test pollution from cached data

## Frontend Testing

**Vue/TypeScript:**
- No test files found in `vue3/` directory
- Test infrastructure configured in `tsconfig.vitest.json`
- `vitest` configured but no active test suite

---

*Testing analysis: 2026-05-30*

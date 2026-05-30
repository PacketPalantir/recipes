# Coding Conventions

**Analysis Date:** 2026-05-30

## Naming Patterns

**Files:**
- Python modules use snake_case: `permission_helper.py`, `ingredient_parser.py`, `recipe_search.py`
- Python files with PascalCase class names may use that in filenames: `HelperFunctions.py`, `CustomStorageClass.py`, `AllAuthCustomAdapter.py`
- Vue/TypeScript components use camelCase: `useNavigation.ts`, `UserPreferenceStore.ts`, `useDebouncedSearch.ts`
- Vue component directories follow component name pattern

**Functions and Methods:**
- Python functions use snake_case: `str2bool()`, `match_or_fuzzymatch()`, `get_active_space()`, `get_model_name()`
- Python Django methods follow convention: `get_or_create()`, `add_to_class()`, `get_descendants_and_self()`
- Vue composable functions use `use*` prefix: `useNavigation()`, `useDjangoUrls()`, `useFileApi()`, `useModelEditorFunctions()`
- Store functions follow Pinia pattern with explicit method definitions

**Variables:**
- Python module constants use UPPER_CASE: `DICTIONARY`, `CACHE_KEY`, `DEVICE_SETTINGS_KEY`
- Python instance variables use snake_case: `self.space`, `self.user`, `self.active_space`
- Vue ref variables use camelCase: `deviceSettings`, `userSettings`, `activeSpace`, `isPrintMode`
- Test fixture names use lowercase with underscores: `u1_s1` (user 1 in space 1), `a1_s2` (admin 1 in space 2), `g1_s1` (guest 1 in space 1)
- Fixture naming convention: `{role}{number}_{space}` where role is a/u/g (admin/user/guest), number is 1-2, space is s1/s2
- Unused fixture values named descriptively: `false_`, `non_exist`

**Types:**
- Python type hints using standard Python typing with pipe operator for unions: `tuple[str, ...]`, `SearchQuery | None`
- TypeScript types in separate files under `src/types/`: `Models.ts`, `SearchTypes.ts`, `Settings.ts`

## Code Style

**Formatting:**
- Line length limit: **179 characters** (configured in YAPF, isort, and Prettier)
- Python formatting using YAPF with PEP8 base style
- JavaScript/TypeScript formatting using Prettier
- Tab width: 2 spaces (JavaScript/TypeScript), configurable per language

**YAPF Settings (`pyproject.toml`):**
- `based_on_style = "pep8"`
- `DISABLE_ENDING_COMMA_HEURISTIC = false`
- `COALESCE_BRACKETS = true`
- `DEDENT_CLOSING_BRACKETS = true`
- `INDENT_DICTIONARY_VALUE = true`
- `SPLIT_BEFORE_DOT = true`

**Prettier Settings (`.prettierrc`):**
- `printWidth: 179`
- `trailingComma: "es5"`
- `tabWidth: 2`
- `semi: false` (no semicolons)
- `experimentalTernaries: true`

**Linting:**
- Python: Flake8 with specific ignores for formatting compatibility
- Flake8 config in `.flake8` with `max-line-length = 179`
- Per-file ignores: `cookbook/apps.py:F401` (unused imports allowed)
- Extended ignores: E203 (whitespace before ':'), W503 (line break before binary operator), E712 (comparison to False/True)

## Import Organization

**Python Order:**
1. Standard library imports
2. Third-party imports (Django, DRF, PIL, etc.)
3. Django models and utilities
4. Local app imports

**Example from `cookbook/models.py`:**
```python
import operator
import pathlib
import re
import uuid
from datetime import date, timedelta

import oauth2_provider.models
from annoying.fields import AutoOneToOneField
from django.contrib import auth
from django.contrib.auth.models import Group, User

from recipes.settings import (COMMENT_PREF_DEFAULT, FRACTION_PREF_DEFAULT, ...)
```

**Python isort Configuration:**
- `multi_line_output = 5` (hanging grid grouped)
- `line_length = 179`

**Vue/TypeScript Path Aliases:**
- `@/` points to `src/`
- `@/openapi` - generated OpenAPI client
- `@/stores/` - Pinia stores
- `@/composables/` - Vue composables
- `@/types/` - TypeScript type definitions

## Error Handling

**Patterns:**
- Explicit exception types caught and handled: `except IntegrityError as e:`, `except AttributeError:`, `except ValidationError`
- Django-specific exceptions used: `Http404`, `ObjectDoesNotExist`, `BadHeaderError`
- DRF exceptions used: `NotFound`, `ValidationError` from `rest_framework.exceptions`
- Custom error messages via `ValidationError` with descriptive messages

**Example from `serializer.py`:**
```python
try:
    return float(data.replace(',', '.'))
except ValueError:
    raise ValidationError('A valid number is required')
```

**Example from `models.py`:**
```python
try:
    return self.userspace_set.filter(active=True).first().space
except AttributeError:
    return None
```

## Logging

**Framework:** Python `logging` module via Django logging configuration; Vue uses `console.*` methods

**Patterns:**
- Print statements used in test files for debugging output: `print('Expected : ', ...)`
- Django signals fire for model changes (defined in `signals.py`)
- Tracebacks captured in serializers: `import traceback`
- No centralized logging infrastructure; Django logs to console/file based on `LOGGING` setting

## Comments

**When to Comment:**
- Document complex business logic: seen in `TreeManager.get_or_create()` explaining ManyToMany field handling
- Document exceptions in code: "TODO" comments mark future improvements
- Document non-obvious algorithm decisions
- Docstrings for public methods and functions

**JSDoc/TSDoc:**
- Vue composables and stores use JSDoc style comments
- Example from `UserPreferenceStore.ts`:
```typescript
/**
 * settings only saved on device to allow per device customization
 */
let deviceSettings = useStorage(...)
```

**Python Docstrings:**
- Function docstrings document parameters and return values
- Example from `permission_helper.py`:
```python
def get_allowed_groups(groups_required):
    """
    Builds a list of all groups equal or higher to the provided groups
    :param groups_required: list or tuple of groups
    :return: tuple of groups
    """
```

## Function Design

**Size:** Functions tend to be focused on single concerns; complex operations broken into helper functions

**Parameters:**
- Use explicit keyword arguments for clarity in function calls
- Django ORM methods use kwargs for filtering: `objects.filter(name__iexact=kwargs['name'], space=kwargs['space'])`
- Factory pattern methods accept `**kwargs` for flexibility

**Return Values:**
- Functions return tuples when multiple values needed: `match_or_fuzzymatch()` returns `(key, score)`
- Query methods return None or empty structures for missing data: `None`, `[]`, `{}`
- Custom field `to_representation()` normalizes output: `round(value, 4).normalize()`

## Module Design

**Exports:**
- Helper modules export specific functions needed elsewhere
- No wildcard imports observed
- Factory modules use `@register` decorator from `pytest_factoryboy`

**Barrel Files:**
- `cookbook/tests/factories/__init__.py` defines all factories in single file
- `cookbook/helper/` modules are separate files, not a barrel export

**Django App Structure:**
- `models.py` defines database models
- `serializer.py` defines DRF serializers
- `managers.py` defines custom QuerySet and Manager classes
- `views/` directory contains view modules organized by function (api.py, views.py, import_export.py, telegram.py)
- `helper/` directory contains utility functions organized by domain
- `integration/` directory contains third-party service integrations
- `tests/` directory mirrors source structure with api/, other/, views/, resources/, docs/ subdirectories

---

*Convention analysis: 2026-05-30*

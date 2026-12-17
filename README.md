# pytest-eo

[![codecov](https://codecov.io/gh/RaulIQ/pytest-eo/graph/badge.svg)](https://codecov.io/gh/RaulIQ/pytest-eo)

`pytest --eo` is a strict quality gate in the spirit of
[Qulice](https://github.com/yegor256/qulice), built from ready-made tools.
The plugin runs the tools, reads their reports, and shows each tool as a
separate test. The package adds its own checks for production code, tests
and suppressions.

| Test              | Tool                                           |
|-------------------|------------------------------------------------|
| `eo::ruff`        | `ruff check`, all rules (`select = ["ALL"]`)   |
| `eo::ruff-format` | `ruff format --check`                          |
| `eo::mypy`        | `mypy --strict`                                |
| `eo::flake8`      | `flake8` with [pyeo](https://pypi.org/project/eo-styleguide/) (Elegant Objects rules) |
| `eo::suppressions`| `# noqa` and `# ruff: ignore` comments         |

The Elegant Objects rules enabled so far, most of them from
[pyeo](https://github.com/blablatdinov/pyeo) and the rest from its sibling
packages:

| Code     | Rule                                         | Package |
|----------|----------------------------------------------|---------|
| `FIN100` | every class is `@final`                      | pyeo    |
| `PEO101` | `__init__` contains only assignments         | pyeo    |
| `PEO102` | `@classmethod` contains only a `cls()` call  | pyeo    |
| `PEO200` | every class is frozen (immutable)            | pyeo    |
| `PEO300` | no class names ending in "-er"               | pyeo    |
| `PEO301` | no public attributes                         | pyeo    |
| `PEO400` | no static methods                            | pyeo    |
| `PEO500` | no `@property`, a getter in disguise         | pyeo    |
| `PEO601` | no methods starting with `get`               | pyeo    |
| `PEO602` | no getter methods                            | pyeo    |
| `PEO700` | no introspection, casting, or reflection     | pyeo    |
| `NPM100` | no private functions or methods              | [flake8-no-private-methods](https://github.com/blablatdinov/flake8-no-private-methods) |
| `OVR100` | every public method is an `@override` of an interface method | [flake8-override](https://github.com/blablatdinov/flake8-override) |
| `FOC100` | one public class per module                  | [flake8-one-class](https://github.com/blablatdinov/flake8-one-class) |

mypy runs with `explicit-override` and `warn_unreachable` on top of
`--strict`: an `@override` must override a real method, every overriding
method must say so, and code that can never run is an error.
Python 3.11 has no `typing.override`; import it from `typing_extensions`.

The package also brings a flake8 plugin of its own, with rules in the spirit
of "Angry Tests" for the files pytest collects (`test_*.py`, `*_test.py`):

| Code     | Rule                                                     |
|----------|----------------------------------------------------------|
| `TST100` | a test ends with its only assertion, or with `pytest.raises` |
| `TST200` | a test module keeps no constants, except `pytest_plugins` |
| `TST300` | an assertion carries a negative message, such as `"x doesnt y"` |

More rules of its own cover every file, tests or not:

| Code     | Rule                                                     |
|----------|----------------------------------------------------------|
| `ENC100` | a class encapsulates one to four attributes; a `Protocol` is exempt |
| `BOD100` | a function body holds no blank lines, except around a nested `def` or `class` |
| `BOD200` | a function body holds no comments, except suppressions |
| `NST100` | an expression nests at most `max-call-depth` calls inside each other, 6 by default |

The following rules apply to production modules. They skip paths under
`tests/`, files named `test_*.py` or `*_test.py`, and `conftest.py`.

| Code     | Rule                                                     |
|----------|----------------------------------------------------------|
| `ENC200` | module-level functions must belong to an object |
| `ENC201` | no nested function definitions, even without captures |
| `ENC202` | no functions or lambdas that capture an enclosing function's locals |
| `ENC203` | no `global` declarations left uncovered by Ruff's `PLW0603` |
| `ENC204` | no `nonlocal` declarations |
| `ENC300` | fields must not hold known mutable containers |
| `ENC301` | a method that changes its own state must not return data |
| `ENC400` | no `None` arguments, defaults or nullable parameter types |
| `ENC401` | no explicit `None` results or nullable return types |

The function rules cover `def` and `async def`. At module level, `main`, pytest hooks
named `pytest_*` and fixtures decorated with `@pytest.fixture` or `@fixture`
(with or without arguments) may stand alone. Their bodies are still checked.
Python's symbol table distinguishes captures (including reads) from globals,
shadowing parameters and default arguments. A nested function can break both
`ENC201` and `ENC202`. Ruff handles direct global updates. `ENC203` also covers
read-only declarations and indirect bindings such as loop targets.

A frozen dataclass can still hold a mutable value. `ENC300` checks field
annotations, direct initializers and constructor assignments for `list`,
`dict`, `set` and `deque`, including nested types and tuple elements.
For example, `tuple[int, ...]` passes and `tuple[int, list[str]]` fails.

`ENC301` checks the whole method for writes to the receiver and common
container operations such as `append`, `update` and `pop`. It rejects
`return self._items.pop()` and allows a query that builds a new immutable
object without changing the original. It does not distinguish execution
paths. Review aliases, custom containers, side effects in other calls and
method names by hand.

`ENC400` checks positional and keyword arguments at the call site and in
signatures. Both rules recognize `Optional[T]`, `Union[T, None]` and
`T | None`, including quoted annotations. A command may declare `-> None`
and use a bare `return`. An explicit `return None` fails. These checks do
not trace values through variables, type aliases or other functions.
A required third-party signature can use a reasoned one-line suppression,
as in `EoItem.repr_failure` for pytest's `style=None` default.

As in Qulice, which rejects plain JUnit assertions, a test asserts through a
Hamcrest matcher, never through a plain `assert`; ruff's `S101` stays on in
tests too. PyHamcrest comes with the package:

```python
from hamcrest import assert_that, equal_to


def test_checks_the_whole_directory_by_default(tmp_path: Path) -> None:
    assert_that(
        Project(EoTable(tmp_path / "pyproject.toml"), tmp_path).paths(),
        equal_to((".",)),
        "Project doesnt check the whole directory by default",
    )
```

A rule may be suppressed on one line only, with a reason:
`# noqa: PEO200 - pytest.Item is mutable by design`, or
`# ruff: ignore[unused-import] - re-exported for plugins`.
`eo::suppressions` enforces it:

| Code     | Rule                                                     |
|----------|----------------------------------------------------------|
| `SUP001` | a suppression gives a reason after ` - `                 |
| `SUP002` | a suppression never names `TID251` (`banned-api`), the ban on mocks |
| `SUP003` | nothing suppresses past one line: no `# ruff: noqa`, `file-ignore` or `disable`, no `# flake8: noqa`, no `# mypy:` comment, no `# type: ignore` above the code |

ruff already rejects a bare `# noqa` (`PGH004`), a bare `# type: ignore`
(`PGH003`) and an unused `# noqa` for its own codes (`RUF100`).

The configuration is bundled with the package (`src/pytest_eo/config/`)
and cannot be overridden by a project. A project may only say what to
check, what to skip, and how deep calls may nest:

```toml
[tool.eo]
paths = ["src", "tests"]    # default: src and tests, if they exist
exclude = ["generated/"]
max-call-depth = 6          # default: 6
```

`NST100` counts calls nested through arguments only, so a chain of methods
such as `box.state().to_msg()` stays one level deep.

## Usage

```sh
pip install 'pytest-eo==0.6.0'
pytest --eo
```

Without `--eo` the plugin does nothing. Pin an exact version: every version
of the rules is a version of the package, so pip installs new rules only
when the version in the requirement changes.

## Claude Code hooks

This repository runs the gate on every Claude Code session that works in it:
after Claude edits a `.py`, `.toml`, `.ini` or `.cfg` file, and again before
it finishes. When the gate is red, the findings go back to Claude and it has
to fix them. If the gate is still red after one retry, Claude may stop, and
you see a warning instead.

To get the same in another project:

1. Install pytest-eo into the project's `.venv`.
2. Copy `.claude/hooks/eo-gate.sh` into the same place in that project and
   make it executable.
3. Copy the `hooks` block of `.claude/settings.json` into that project's
   `.claude/settings.json`, merging it with what is already there.
4. Commit both files, so everyone who opens the project with Claude Code gets
   the gate, and run `/hooks` once in an open session to load them.

## Development

```sh
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
make check
```

`make check` runs the tests and `pytest --eo` on the plugin itself; Rultor
merges on it. `make coverage` measures lines and branches, counting the
pytest subprocesses of the end-to-end tests too, and writes `coverage.xml`,
which GitHub Actions sends to Codecov on every push and pull request.

`pyproject.toml` on `main` always says `version = "0.0.0"`; a real version
exists only in a tag. To release, comment in any issue, with the version in
backticks, since Rultor reads nothing else:

```text
@rultor release, tag is `0.3.0`
```

Rultor writes the version into `pyproject.toml`, runs
`make check`, commits the result on a side branch and pushes only the tag.
GitHub Actions builds that tag and uploads it to PyPI through Trusted
Publishing, so no token is stored anywhere.
Every change to the rules or the bundled configuration ships in a release:
raise the minor number for a new or stricter rule and the patch number for a
fix.

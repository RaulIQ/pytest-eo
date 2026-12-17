import pytest
from hamcrest import assert_that, contains_string, equal_to


def project(pytester: pytest.Pytester, source: str) -> pytest.Pytester:
    pytester.makepyprojecttoml('[tool.eo]\npaths = ["src"]\n')
    package = pytester.path / "src" / "tidy"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text('"""A package under the gate."""\n')
    (package / "box.py").write_text(source)
    return pytester


def test_does_nothing_without_the_option(pytester: pytest.Pytester) -> None:
    result = project(pytester, "import os\n").runpytest_subprocess()
    assert_that(
        result.ret,
        equal_to(pytest.ExitCode.NO_TESTS_COLLECTED),
        "the plugin doesnt stay idle without --eo",
    )


def test_passes_every_tool_on_tidy_code(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A tidy package."""\n'
        "\n"
        "\n"
        "def main(number: int) -> int:\n"
        '    """Return twice the number."""\n'
        "    return number * 2\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.parseoutcomes(),
        equal_to({"passed": 5}),
        "tidy code doesnt pass every tool",
    )


def test_fails_every_tool_on_sloppy_code(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A sloppy package."""\n'
        "import os\n"
        "\n"
        "\n"
        "class Box:\n"
        "    pass\n"
        "\n"
        "\n"
        "def double(number):\n"
        "    return number*2  # noqa: E226\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.parseoutcomes(),
        equal_to({"failed": 5}),
        "sloppy code doesnt fail every tool",
    )


def test_refuses_to_suppress_the_ban_on_mocks(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        '"""A package that sneaks a mock in."""\n'
        "\n"
        "from unittest import mock  # noqa: TID251 - just this once\n"
        "\n"
        '__all__ = ["mock"]\n',
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("[suppressions:SUP002]"),
        "a suppressed ban on mocks doesnt fail the gate",
    )


def test_reports_static_methods(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A package with a static method."""\n'
        "\n"
        "\n"
        "class Money:\n"
        "    @staticmethod\n"
        "    def parse(text):\n"
        "        return int(text)\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("[flake8:PEO400]"),
        "a static method doesnt fail the gate",
    )


def test_reports_class_names_ending_in_er(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A package with a class named after a doer."""\n'
        "\n"
        "from typing import final\n"
        "\n"
        "\n"
        "@final\n"
        "class Parser:\n"
        '    """Turns text into numbers."""\n',
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:7:1: [flake8:PEO300]"),
        "a class name ending in -er doesnt fail the gate",
    )


def test_reports_reflection(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A package that asks an object for its type."""\n'
        "\n"
        "\n"
        "def size(box: object) -> int:\n"
        '    """Count the items of a list and nothing else."""\n'
        "    return len(box) if isinstance(box, list) else 0\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:6:24: [flake8:PEO700]"),
        "a call to isinstance doesnt fail the gate",
    )


def test_reports_properties(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A package with a getter in disguise."""\n'
        "\n"
        "from typing import final\n"
        "\n"
        "\n"
        "@final\n"
        "class Kettle:\n"
        '    """Boils water."""\n'
        "\n"
        "    @property\n"
        "    def volume(self) -> int:\n"
        '        """Return how much it holds."""\n'
        "        return 17\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:11:5: [flake8:PEO500]"),
        "a property doesnt fail the gate",
    )


def test_reports_a_class_with_too_many_attributes(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        '"""A package with a class that holds too much."""\n'
        "\n"
        "from dataclasses import dataclass\n"
        "from typing import final\n"
        "\n"
        "\n"
        "@final\n"
        "@dataclass(frozen=True)\n"
        "class Parcel:\n"
        '    """Travels by mail."""\n'
        "\n"
        "    sender: str\n"
        "    receiver: str\n"
        "    weight: int\n"
        "    stamp: str\n"
        "    route: str\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:9:1: [flake8:ENC100]"),
        "a class with five attributes doesnt fail the gate",
    )


def test_reports_public_attributes(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A package with an object that shows its insides."""\n'
        "\n"
        "from dataclasses import dataclass\n"
        "from typing import final\n"
        "\n"
        "\n"
        "@final\n"
        "@dataclass(frozen=True)\n"
        "class Ticket:\n"
        '    """Lets one in."""\n'
        "\n"
        "    seat: str\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:12:5: [flake8:PEO301]"),
        "a public attribute doesnt fail the gate",
    )


def test_reports_blank_lines_in_a_function(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A package that splits a function in two."""\n'
        "\n"
        "\n"
        "def triple(number: int) -> int:\n"
        '    """Return three times the number."""\n'
        "    twice = number * 2\n"
        "\n"
        "    return twice + number\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:7:1: [flake8:BOD100]"),
        "a blank line in a function doesnt fail the gate",
    )


def test_reports_comments_in_a_function(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A package that explains a function from inside."""\n'
        "\n"
        "\n"
        "def triple(number: int) -> int:\n"
        '    """Return three times the number."""\n'
        "    # add the number to its double\n"
        "    return number * 2 + number\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:6:5: [flake8:BOD200]"),
        "a comment in a function doesnt fail the gate",
    )


def test_reports_calls_nested_too_deep(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A package that nests calls too deep."""\n'
        "\n"
        "TOTAL = abs(abs(abs(abs(abs(abs(abs(-1)))))))\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:3:9: [flake8:NST100]"),
        "calls nested seven deep dont fail the gate",
    )


def test_takes_the_call_depth_from_the_project(
    pytester: pytest.Pytester,
) -> None:
    project(
        pytester,
        '"""A package that nests calls a little."""\n'
        "\n"
        "TOTAL = abs(abs(abs(-1)))\n",
    ).makepyprojecttoml('[tool.eo]\npaths = ["src"]\nmax-call-depth = 2\n')
    assert_that(
        pytester.runpytest_subprocess("--eo").stdout.str(),
        contains_string("tidy/box.py:3:9: [flake8:NST100]"),
        "the call depth of the project doesnt reach the gate",
    )


def test_reports_private_methods(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A package that hides a function."""\n'
        "\n"
        "\n"
        "def _half(number: int) -> int:\n"
        '    """Return half of the number."""\n'
        "    return number // 2\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:4:1: [flake8:NPM100]"),
        "a private function doesnt fail the gate",
    )


def test_reports_public_methods_after_private_ones(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        '"""A package with a public method after a private one."""\n'
        "\n"
        "\n"
        "class House:\n"
        "    def _floors(self):\n"
        "        return 1\n"
        "\n"
        "    def area(self):\n"
        "        return 5\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:8:5: [flake8:OVR100]"),
        "a public method after a private one doesnt fail the gate",
    )


def test_reports_blocks_nested_too_deep(pytester: pytest.Pytester) -> None:
    result = project(
        pytester,
        '"""A package with blocks nested too deep."""\n'
        "\n"
        "\n"
        "def depth(flag: bool) -> int:\n"
        '    """Count how deep the flag goes."""\n'
        "    if flag:\n"
        "        if flag:\n"
        "            if flag:\n"
        "                if flag:\n"
        "                    if flag:\n"
        "                        if flag:\n"
        "                            return 6\n"
        "    return 0\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:6:5: [ruff:PLR1702]"),
        "blocks nested too deep dont fail the gate",
    )


def test_reports_functions_with_five_arguments(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        '"""A package with a wide function."""\n\n\n'
        "def total(a: int, b: int, c: int, d: int, e: int) -> int:\n"
        '    """Add the numbers up."""\n'
        "    return a + b + c + d + e\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:4:5: [ruff:PLR0913]"),
        "five arguments dont fail the gate",
    )


def test_refuses_to_suppress_the_ban_on_mocks_by_name(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        '"""A package that sneaks a mock in by name."""\n\n'
        "from unittest import mock  # ruff: ignore[banned-api] - just once\n\n"
        '__all__ = ["mock"]\n',
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("[suppressions:SUP002]"),
        "a ruff ignore of the ban on mocks doesnt fail the gate",
    )


def test_reports_a_test_with_two_assertions(pytester: pytest.Pytester) -> None:
    gate = project(pytester, '"""A box under the gate."""\n')
    (gate.path / "src" / "tidy" / "test_box.py").write_text(
        '"""Tests of a box."""\n\n\n'
        "def test_lid() -> None:\n"
        '    """Open the lid twice."""\n'
        "    assert len('lid') == 3\n"
        "    assert 'lid'.upper() == 'LID'\n",
    )
    assert_that(
        gate.runpytest_subprocess("--eo").stdout.str(),
        contains_string("tidy/test_box.py:4:1: [flake8:TST100]"),
        "a test with two assertions doesnt fail the gate",
    )


def test_reports_a_constant_shared_by_tests(pytester: pytest.Pytester) -> None:
    gate = project(pytester, '"""A box under the gate."""\n')
    (gate.path / "src" / "tidy" / "test_box.py").write_text(
        '"""Tests of a box."""\n\nWIDTH = 31\n',
    )
    assert_that(
        gate.runpytest_subprocess("--eo").stdout.str(),
        contains_string("tidy/test_box.py:3:1: [flake8:TST200]"),
        "a constant shared by tests doesnt fail the gate",
    )


def test_reports_an_assertion_without_a_message(
    pytester: pytest.Pytester,
) -> None:
    gate = project(pytester, '"""A box under the gate."""\n')
    (gate.path / "src" / "tidy" / "test_box.py").write_text(
        '"""Tests of a box."""\n\n\n'
        "def test_lid() -> None:\n"
        '    """Open the lid."""\n'
        "    assert len('lid') == 3\n",
    )
    assert_that(
        gate.runpytest_subprocess("--eo").stdout.str(),
        contains_string("tidy/test_box.py:6:5: [flake8:TST300]"),
        "an assertion without a message doesnt fail the gate",
    )


def test_reports_a_plain_assert_in_tests(pytester: pytest.Pytester) -> None:
    pytester.makepyprojecttoml('[tool.eo]\npaths = ["tests"]\n')
    (pytester.path / "tests").mkdir()
    (pytester.path / "tests" / "__init__.py").write_text('"""Tests."""\n')
    (pytester.path / "tests" / "test_lid.py").write_text(
        "def test_lid() -> None:\n"
        '    assert len("lid") == 3, "the lid isnt three letters long"\n',
    )
    assert_that(
        pytester.runpytest_subprocess("--eo").stdout.str(),
        contains_string("tests/test_lid.py:2:5: [ruff:S101]"),
        "a plain assert in tests doesnt fail the gate",
    )


def test_passes_a_test_written_with_hamcrest(pytester: pytest.Pytester) -> None:
    pytester.makepyprojecttoml('[tool.eo]\npaths = ["tests"]\n')
    (pytester.path / "tests").mkdir()
    (pytester.path / "tests" / "__init__.py").write_text('"""Tests."""\n')
    (pytester.path / "tests" / "test_rope.py").write_text(
        "from hamcrest import assert_that, has_length\n\n\n"
        "def test_rope() -> None:\n"
        '    assert_that("rope", has_length(4), "the rope isnt four long")\n',
    )
    assert_that(
        pytester.runpytest_subprocess("--eo").parseoutcomes(),
        equal_to({"passed": 6}),
        "a test written with hamcrest doesnt pass every tool and itself",
    )


def test_refuses_to_suppress_the_ban_on_mocks_file_wide(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        "# ruff: file-ignore[banned-api] - the whole module is legacy\n"
        '"""A package that sneaks a mock in for the whole file."""\n\n'
        "from unittest import mock\n\n"
        '__all__ = ["mock"]\n',
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:1:1: [suppressions:SUP003]"),
        "a file-wide ruff suppression doesnt fail the gate",
    )


def test_refuses_to_switch_flake8_off_for_a_file(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        "# flake8: noqa\n"
        '"""A package that hides a mutable class from flake8."""\n\n\n'
        "class Box:\n"
        '    """A box."""\n',
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:1:1: [suppressions:SUP003]"),
        "a file-wide flake8 noqa doesnt fail the gate",
    )


def test_reports_a_tool_that_cannot_run(pytester: pytest.Pytester) -> None:
    pytester.makepyprojecttoml('[tool.eo]\npaths = ["nowhere"]\n')
    assert_that(
        pytester.runpytest_subprocess("--eo").stdout.str(),
        contains_string("tool failure: mypy exited unexpectedly (status 2)"),
        "a tool that cannot run isnt reported as a tool failure",
    )


def test_reports_a_file_that_isnt_utf8(pytester: pytest.Pytester) -> None:
    pytester.makepyprojecttoml('[tool.eo]\npaths = ["src"]\n')
    (pytester.path / "src").mkdir()
    (pytester.path / "src" / "latin.py").write_bytes(b'name = "caf\xe9"\n')
    assert_that(
        pytester.runpytest_subprocess("--eo").stdout.str(),
        contains_string("'utf-8' codec can't decode byte 0xe9"),
        "a file that isnt utf-8 doesnt fail the suppression check loudly",
    )


def test_reports_a_module_function_at_its_definition(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        '"""Coordinate transformations."""\n\n\n'
        "def forward(offset: float, point: float) -> float:\n"
        '    """Translate a position along one axis."""\n'
        "    return offset + point\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string(
            'tidy/box.py:4:1: [flake8:ENC200] module-level function "forward" '
            "must belong to an object",
        ),
        "a module function isnt reported at its definition",
    )


def test_reports_a_nested_coroutine_without_captures(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        "def main():\n    async def pulse():\n        return 17\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.stdout.str(),
        contains_string("tidy/box.py:2:5: [flake8:ENC201]"),
        "a nested coroutine without captures doesnt fail the gate",
    )


def findings(result: pytest.RunResult, *codes: str) -> tuple[str, ...]:
    return tuple(
        line.partition("box.py:")[2].partition("]")[0] + "]"
        for line in result.stdout.lines
        if not line.startswith("FAILED ")
        and "box.py:" in line
        and any(f":{code}]" in line for code in codes)
    )


def test_reports_captures_and_nonlocal_writes(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        "def main(step):\n"
        "    total = 0\n"
        "    def tick():\n"
        "        nonlocal total\n"
        "        total += 1\n"
        "    return lambda: step\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        findings(result, "ENC201", "ENC202", "ENC204"),
        equal_to(
            (
                "3:5: [flake8:ENC201]",
                "3:5: [flake8:ENC202]",
                "4:9: [flake8:ENC204]",
                "6:12: [flake8:ENC202]",
            )
        ),
        "closures and nonlocal writes arent reported",
    )


def test_reports_globals_that_ruff_misses_only_once(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        "def main():\n"
        "    global step\n"
        "    for step in range(3):\n"
        "        pass\n"
        "    global total\n"
        "    total = 19\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        findings(result, "PLW0603", "ENC203"),
        equal_to(("5:12: [ruff:PLW0603]", "2:5: [flake8:ENC203]")),
        "global declarations arent divided between flake8 and ruff",
    )


def test_rejects_mutable_fields_and_queries_that_mutate(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        "from dataclasses import dataclass\n\n"
        "@dataclass(frozen=True)\n"
        "class Pile:\n"
        "    _items: list[int]\n"
        "    _pairs: tuple[int, dict[str, int]]\n"
        "    _fixed: tuple[int, ...]\n"
        "    def take(self):\n"
        "        return self._items.pop()\n"
        "    def more(self):\n"
        "        return Pile([1], self._pairs, self._fixed + (7,))\n"
        "    def clear(self) -> None:\n"
        "        self._items.clear()\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        findings(result, "ENC300", "ENC301"),
        equal_to(
            (
                "5:5: [flake8:ENC300]",
                "6:5: [flake8:ENC300]",
                "8:5: [flake8:ENC301]",
            ),
        ),
        "mutable fields and a destructive query arent reported separately",
    )


def test_rejects_none_in_arguments_and_results(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        "from typing import Optional\n"
        "async def main(\n"
        "    size: int | None,\n"
        "    step: int = None,\n"
        ") -> Optional[int]:\n"
        "    send(None, tag=None)\n"
        "    return None\n"
        "def pytest_configure(config: object) -> None:\n"
        "    return\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        findings(result, "ENC400", "ENC401"),
        equal_to(
            (
                "3:11: [flake8:ENC400]",
                "4:17: [flake8:ENC400]",
                "5:6: [flake8:ENC401]",
                "6:10: [flake8:ENC400]",
                "6:20: [flake8:ENC400]",
                "7:12: [flake8:ENC401]",
            ),
        ),
        "None arguments and results arent reported at their expressions",
    )


def test_reports_nonlocal_even_when_the_name_is_unbound(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        "def main():\n    nonlocal missing\n    send(None)\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        findings(result, "ENC204", "ENC400"),
        equal_to(("2:5: [flake8:ENC204]", "3:10: [flake8:ENC400]")),
        "diagnostics arent preserved for an unbound nonlocal",
    )


def test_accepts_pytest_callbacks_and_a_lambda_without_captures(
    pytester: pytest.Pytester,
) -> None:
    result = project(
        pytester,
        '"""A pytest plugin."""\n\n'
        "import pytest\n\n\n"
        "@pytest.fixture\n"
        "def scores() -> tuple[int, ...]:\n"
        '    """Provide some scores."""\n'
        "    return (3, 5, 1)\n\n\n"
        "def pytest_addoption(parser: pytest.Parser) -> None:\n"
        '    """Register a switch."""\n'
        '    parser.addoption("--tally", action="store_true")\n\n\n'
        "def main() -> int:\n"
        '    """Find the smallest score by magnitude."""\n'
        "    return min((3, -5, 1), key=lambda score: score * score)\n",
    ).runpytest_subprocess("--eo")
    assert_that(
        result.parseoutcomes(),
        equal_to({"passed": 5}),
        "valid callbacks and a lambda without captures dont pass every tool",
    )

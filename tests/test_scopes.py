import symtable

from hamcrest import assert_that, equal_to

from pytest_eo.scopes import Scopes


def test_visits_function_scopes_inside_classes_in_order() -> None:
    table = symtable.symtable(
        "class Reed:\n    def grow(self): pass\ndef main(): pass",
        "bed.py",
        "exec",
    )
    assert_that(
        tuple(scope.get_name() for scope in Scopes(table)),
        equal_to(("Reed", "grow", "main")),
        "the method scope isnt visited before the next definition",
    )

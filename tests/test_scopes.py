from hamcrest import assert_that, equal_to

from pytest_eo.scopes import Scopes


def test_visits_function_scopes_inside_classes_in_order() -> None:
    scopes = Scopes(
        "class Reed:\n    def grow(self): pass\ndef main(): pass",
        "bed.py",
    )
    assert_that(
        tuple(scope.get_name() for scope in scopes),
        equal_to(("Reed", "grow", "main")),
        "the method scope isnt visited before the next definition",
    )

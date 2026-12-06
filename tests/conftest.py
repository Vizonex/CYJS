import pytest

from cyjs._cyjs import Context, Runtime


@pytest.fixture()
def rt():
    return Runtime()


@pytest.fixture()
def ctx() -> Context:
    return Context()

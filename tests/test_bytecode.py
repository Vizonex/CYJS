import cyjs
import pytest

# NOTE: Tests are based off python quickjs-ng.
# There are used to verify that cyjs works correctly.


def test_compile_returns_bytes(ctx: cyjs.Context) -> None:
    code = ctx.compile_bytecode("1 + 2")
    assert isinstance(code, bytes)
    # ensure we have bytecode.
    assert code


def test_compile_does_not_run_script(ctx: cyjs.Context) -> None:
    ctx.compile_bytecode("globalThis.ran = true")
    assert ctx.eval("typeof globalThis.ran === 'undefined' ? null : 1") is None


def test_eval_bytecode_returns_result_like_eval(ctx: cyjs.Context):
    source = "40 + 2"
    assert ctx.eval_bytecode(ctx.compile_bytecode(source)) == ctx.eval(source)


def test_eval_bytecode_defines_globals(ctx: cyjs.Context):
    ctx.eval_bytecode(ctx.compile_bytecode("function add(a, b) { return a + b; }"))
    assert ctx.eval("add(40, 2)") == 42


def test_bytecode_runs_in_a_fresh_context(ctx: cyjs.Context):
    code = ctx.compile_bytecode("var x = 6 * 7; x")
    other = cyjs.Context()
    assert other.eval_bytecode(code) == 42
    assert other.eval("x") == 42


def test_bytecode_can_be_run_more_than_once(ctx: cyjs.Context):
    code = ctx.compile_bytecode("globalThis.counter = (globalThis.counter || 0) + 1")
    ctx.eval_bytecode(code)
    ctx.eval_bytecode(code)
    assert ctx.eval("counter") == 2


def test_compile_name_is_used_in_errors(ctx: cyjs.Context):
    code = ctx.compile_bytecode("throw new Error('boom')", "my-script.js")
    with pytest.raises(cyjs.JSError, match=r".*boom.*"):
        ctx.eval_bytecode(code)


def test_compile_syntax_error_raises(ctx: cyjs.Context):
    with pytest.raises(cyjs.JSError):
        ctx.compile_bytecode("function (")


def test_eval_bytecode_runtime_error_raises(ctx: cyjs.Context):
    code = ctx.compile_bytecode("undefined_function_call()")
    with pytest.raises(cyjs.JSError):
        ctx.eval_bytecode(code)


def test_eval_bytecode_rejects_non_bytes(ctx: cyjs.Context):
    with pytest.raises(TypeError):
        ctx.eval_bytecode("1 + 2")


def test_eval_bytecode_rejects_garbage(ctx: cyjs.Context):
    with pytest.raises(cyjs.JSError):
        ctx.eval_bytecode(b"not bytecode at all")


def test_eval_bytecode_rejects_truncated_bytecode(ctx: cyjs.Context):
    code = ctx.compile_bytecode("var a = 1; var b = 2; a + b")
    with pytest.raises(cyjs.JSError):
        ctx.eval_bytecode(code[: len(code) // 2])


def test_compile_rejects_non_str(ctx: cyjs.Context):
    with pytest.raises(TypeError):
        ctx.compile_bytecode(42)


def test_compiled_function_with_python_callback(ctx: cyjs.Context):
    def py_double(x: float):
        return x * 2

    ctx.set("py_double", ctx.add_function(py_double))
    code = ctx.compile_bytecode("py_double(21)")
    assert ctx.eval_bytecode(code) == 42

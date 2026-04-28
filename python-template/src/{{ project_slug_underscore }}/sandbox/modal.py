"""Modal sandbox — runs each snippet in a fresh container."""

import textwrap

from {{ project_slug_underscore }}.settings import get_settings


_WRAPPER_TEMPLATE = textwrap.dedent(
    """
    import io, contextlib, traceback
    stdout, stderr = io.StringIO(), io.StringIO()
    err = None
    try:
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
{% raw %}            exec({code!r}, {})
{% endraw %}    except Exception:
        err = traceback.format_exc()
    print("__SANDBOX_BEGIN__")
    print(stdout.getvalue())
    print("__SANDBOX_STDERR__")
    print(stderr.getvalue())
    if err:
        print("__SANDBOX_ERROR__")
        print(err)
    """
)


class ModalSandbox:
    def __init__(self) -> None:
        import modal

        s = get_settings()
        self._modal = modal
        self._app = modal.App.lookup(s.modal_app_name, create_if_missing=True)
        self._image = modal.Image.debian_slim().pip_install("numpy", "matplotlib", "pandas")

    def run_code(self, code: str):
        from {{ project_slug_underscore }}.sandbox import ExecResult

        wrapper = _WRAPPER_TEMPLATE.format(code=code)

        with self._modal.Sandbox.create("python", "-c", wrapper, image=self._image, app=self._app) as sb:
            sb.wait()
            output = sb.stdout.read()

        stdout = ""
        stderr = ""
        error: str | None = None
        if "__SANDBOX_BEGIN__" in output:
            _, _, rest = output.partition("__SANDBOX_BEGIN__\n")
            if "__SANDBOX_STDERR__" in rest:
                stdout, _, rest = rest.partition("__SANDBOX_STDERR__\n")
            if "__SANDBOX_ERROR__" in rest:
                stderr, _, error_text = rest.partition("__SANDBOX_ERROR__\n")
                error = error_text.strip()
            else:
                stderr = rest
        return ExecResult(
            stdout=stdout.strip(),
            stderr=stderr.strip(),
            error=error,
        )

    def close(self) -> None:
        # Sandboxes are torn down per-snippet via the context manager above.
        pass

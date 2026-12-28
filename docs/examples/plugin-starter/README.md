# PinPilot plugin starter

Copy this directory, including `.github`, into a standalone repository. Update the
package name, ID, version, and device kind in `message_source/plugin.json`, along
with the references in the example test and release script. Open the repository
as your VS Code workspace and select `message_source/` in PinPilot Plugin Development.

## Run before pushing

From the repository root, use Python 3.10 or later. A workspace `.venv` also
lets the extension pick up the same interpreter automatically on Linux and macOS.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m tests
```

If your plugin imports runtime dependencies, also install
`message_source/requirements.txt` into that environment. Keep dependencies used
only by tests in the root `requirements-test.txt`. On Windows, activate the
environment with `.venv\Scripts\Activate.ps1` in PowerShell.

In VS Code, save your work and run **PinPilot: Run Plugin Tests** from the Command
Palette or click **Run plugin tests** in the PinPilot development view. Trust
the workspace when you trust its code. For Remote SSH, open the repository and
create its Python environment on the remote host. The **PinPilot Plugin Tests**
Output channel shows the test log and result.

## Add a test

Add a `test_*.py` file under `tests/`. Use a `unittest.TestCase` with methods named
`test_…`. Import your plugin's entry point, pass mock data and a mock context to
`open_device`, then call a real action and assert its return value or published
event. The example asserts both the result and the value passed to
`context.publish`.

The included GitHub Actions workflow runs `python -m tests` on pull requests
and version tags. On a tag, the release job waits for the test job, builds the
ZIP, and runs PinPilot's runtime validator before publishing it. Update the
runtime file list in `build_zip.py` as you add package files.

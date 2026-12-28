"""Build the starter's installable ZIP from runtime files."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


if __name__ == "__main__":
    package = Path("message_source")
    output = Path("dist/starter-message.pinpilot.zip")
    output.parent.mkdir(exist_ok=True)
    runtime_files = ["plugin.json", "plugin.py"]
    if (package / "requirements.txt").is_file():
        runtime_files.append("requirements.txt")
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for name in runtime_files:
            archive.write(package / name, name)
    print(output)

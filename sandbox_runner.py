
from pathlib import Path
import subprocess
import tempfile

SANDBOX_EXE = Path(
    r"C:\Windows\System32\WindowsSandbox.exe"
)


def start_sandbox():
    if not SANDBOX_EXE.exists():
        raise FileNotFoundError(
            f"Windows Sandbox not found: {SANDBOX_EXE}"
        )

    config = """<Configuration>
      <Networking>Disable</Networking>
      <ClipboardRedirection>Disable</ClipboardRedirection>
      <VGpu>Disable</VGpu>
    </Configuration>
    """

    config_path = (
        Path(tempfile.gettempdir())
        / "CodingAgentTest.wsb"
    )

    config_path.write_text(config, encoding="utf-8")

    subprocess.Popen(
        [str(SANDBOX_EXE), str(config_path)],
        shell=False
    )

    print("Windows Sandbox launch requested.")
    print(f"Configuration: {config_path}")


if __name__ == "__main__":
    start_sandbox()

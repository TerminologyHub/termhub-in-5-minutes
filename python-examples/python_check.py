import os
import re
import shlex
import subprocess
import sys

"""This script reads the README.md file, extracts pytest commands and corresponding sample files, executes the pytest commands, checks that said commands run properly, and updates the sample files with the output."""

healthy_scripts = []
unhealthy_scripts = []
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
SCRIPTS_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "scripts"))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from process_output import print_process_failure, redact_secrets
from termhub_auth import publish_credentials_from_args
from tests.sample_output import SAMPLE_OUTPUT_BEGIN, SAMPLE_OUTPUT_END


README_PATH = os.path.join(BASE_DIR, "README.md")
SAMPLES_DIR = os.path.join(BASE_DIR, "samples")
TOKEN_PATH = os.path.join(BASE_DIR, "temp_token.txt")
COMMANDS = "commands"
FILES = "files"

def mark_healthy(command):
    """Track a successful pytest command without duplicating summary entries."""
    if command not in healthy_scripts:
        healthy_scripts.append(command)


def mark_unhealthy(command):
    """Track a failed pytest command and remove any earlier healthy entry."""
    if command in healthy_scripts:
        healthy_scripts.remove(command)
    if command not in unhealthy_scripts:
        unhealthy_scripts.append(command)

def check_pytest_installation():
    """Verify pytest is available through the current Python interpreter."""
    try:
        subprocess.run([sys.executable, "-m", "pytest", "--version"], capture_output=True, check=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("pytest is not installed or not available in the current Python environment.", file=sys.stderr)
        print("Run `python -m pip install --user -r requirements.txt` from python-examples, or `make python-deps` from the project root.", file=sys.stderr)
        sys.exit(1)

def run_pytest_command(command):
    """Runs a pytest command and returns the raw output."""
    try:
        args = shlex.split(command)
        if args and args[0] == "pytest":
            args = [sys.executable, "-m", "pytest"] + args[1:]
        if "-q" not in args and "--quiet" not in args:
            args.append("-q")
        if "-s" not in args and not any(arg.startswith("--capture") for arg in args):
            args.append("-s")
        result = subprocess.run(args, cwd=BASE_DIR, capture_output=True, text=True)
        if result.returncode == 0:
            mark_healthy(command)
            return result.stdout + result.stderr
        else:
            mark_unhealthy(command)
            print(f"Error executing: {command}", file=sys.stderr)
            print_process_failure("pytest", result)
            return None
    except Exception as e:
        print(f"Exception running pytest: {e}", file=sys.stderr)
        mark_unhealthy(command)
        return None

def extract_sample_output(output):
    """Return only structured sample blocks from pytest output."""
    blocks = []
    current_block = None

    for line in output.splitlines():
        if line.startswith(SAMPLE_OUTPUT_BEGIN):
            label = line.removeprefix(SAMPLE_OUTPUT_BEGIN).strip()
            current_block = [f"{label} sample output:"] if label else ["Sample output:"]
            continue

        if line.startswith(SAMPLE_OUTPUT_END) and current_block is not None:
            blocks.append("\n".join(current_block).rstrip())
            current_block = None
            continue

        if current_block is not None:
            current_block.append(line)

    return "\n\n".join(blocks)

def process_markdown():
    """Parses README.md, extracts pytest commands and corresponding sample files."""
    if not os.path.exists(README_PATH):
        print("Error: README.md not found.")
        sys.exit(1)

    with open(README_PATH, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    sections = []
    # set up each section with commands and corresponding files
    current_section = {COMMANDS: [], FILES: []}
    in_section = False

    for line in lines:
        if line.startswith("### ") and not in_section:
            current_section = {COMMANDS: [], FILES: []}
            in_section = True
            continue

        if line.startswith("[Back to Top]") and in_section:
            in_section = False
            if current_section[COMMANDS]:
                sections.append(current_section)
            current_section = {COMMANDS: [], FILES: []}
            continue

        if in_section:
            if line.startswith("pytest "):
                pytest_command = line.strip()
                current_section[COMMANDS].append(pytest_command)

            file_matches = re.findall(r'`samples/([^`]+)`', line)
            for match in file_matches:
                current_section[FILES].append(f"samples/{match}")

    if in_section and current_section[COMMANDS]:
        sections.append(current_section)

    return sections

def load_saved_token():
    """Load the login test token so later pytest examples can reuse it."""
    if os.path.exists(TOKEN_PATH):
        with open(TOKEN_PATH, "r", encoding="utf-8") as token_file:
            os.environ["TOKEN"] = token_file.read().strip()


def remove_saved_token():
    """Remove the temporary token file produced during sample test runs."""
    if os.path.exists(TOKEN_PATH):
        os.remove(TOKEN_PATH)

def run_sections(sections):
    """Executes pytest commands and updates corresponding sample files."""
    for section in sections:
        for sample_index, pytest_command in enumerate(section[COMMANDS]):
            print(f"Running: {pytest_command}")
            load_saved_token()
            response = run_pytest_command(pytest_command)
            if response is not None and sample_index >= len(section[FILES]):
                mark_unhealthy(pytest_command)
                print(f"No sample file configured in README for {pytest_command}.", file=sys.stderr)
                continue
            if response is not None:
                sample_output = redact_secrets(extract_sample_output(response))
                if not sample_output.strip():
                    mark_unhealthy(pytest_command)
                    print(f"No sample output captured for {pytest_command}.", file=sys.stderr)
                    continue
                os.makedirs(SAMPLES_DIR, exist_ok=True)
                sample_path = os.path.join(BASE_DIR, section[FILES][sample_index])
                with open(sample_path, 'w', encoding='utf-8') as f:
                    f.write(sample_output)
                print(f"Updated: {section[FILES][sample_index]}")
    remove_saved_token()

def report_script_health():
    """Print a health summary for all pytest examples exercised in the run."""
    if(unhealthy_scripts):
        print("Healthy endpoint tests (count {}): ".format(len(healthy_scripts))) if healthy_scripts else None
        for script in healthy_scripts:
            print(script)
        print("Unhealthy endpoint tests (count {}):".format(len(unhealthy_scripts)))
        for script in unhealthy_scripts:
            print(script)
    else:
        print("\nAll " + str(len(healthy_scripts)) + " sample tests executed successfully and all endpoints are healthy.")

if __name__ == "__main__":
    publish_credentials_from_args(sys.argv[1:])
    check_pytest_installation()
    sections = process_markdown()
    run_sections(sections)
    report_script_health()
    sys.exit(1 if unhealthy_scripts else 0)

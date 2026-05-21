import json
import os
import re
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "scripts"))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from process_output import print_process_failure, redact_secrets
from termhub_auth import DEFAULT_API_URL, require_credentials, token_from_env


API_URL = os.environ.get("API_URL", DEFAULT_API_URL)
README_PATH = os.path.join(BASE_DIR, "README.md")
LOGIN_COMMAND = "__curl_login__"
LOGIN_RESPONSE = None
healthy_endpoints = []
unhealthy_endpoints = []
COMMANDS = "commands"
FILES = "files"

def check_jq():
    """Checks if jq is installed."""
    try:
        subprocess.run(["jq", "--version"], check = True, stdout = subprocess.DEVNULL, stderr = subprocess.DEVNULL)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("Error: jq is not installed. Please install jq to process JSON output.", file = sys.stderr)
        sys.exit(1)

def request_access_token_with_curl(username, password):
    """Request a bearer token using curl while keeping credentials out of argv."""
    auth_url = f"{API_URL.rstrip('/')}/auth/token"
    payload = json.dumps({
        "grant_type": "username_password",
        "username": username,
        "password": password,
    })
    result = subprocess.run(
        [
            "curl",
            "-sS",
            "-X",
            "POST",
            auth_url,
            "-H",
            "Content-type: application/json",
            "--data-binary",
            "@-",
        ],
        input=payload,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"Error executing cURL login against {auth_url}", file=sys.stderr)
        print_process_failure("curl", result)
        raise SystemExit(1)

    try:
        body = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        print(f"Login response from {auth_url} was not JSON: {error}", file=sys.stderr)
        raise SystemExit(1) from error

    access_token = body.get("access_token")
    if not access_token:
        print(f"No access_token found in login response from {auth_url}.", file=sys.stderr)
        print(redact_secrets(result.stdout), file=sys.stderr)
        raise SystemExit(1)

    return access_token, redact_secrets(result.stdout)


def get_auth_token():
    """Resolve credentials and request the bearer token used by README curls."""
    global LOGIN_RESPONSE
    token = token_from_env()
    if token:
        return token

    username, password = require_credentials(sys.argv[1:], "python curl_check.py <username> <password>")
    token, LOGIN_RESPONSE = request_access_token_with_curl(username, password)
    return token


def command_for_shell(command):
    """Adapt README shell variables for Python's platform-default shell."""
    if sys.platform == "win32":
        return command.replace("$token", "%token%").replace("$API_URL", "%API_URL%")
    return command


def run_curl_command(command, endpoint, token):
    """Runs a curl command and returns the raw output."""
    try:
        if command == LOGIN_COMMAND:
            if LOGIN_RESPONSE is None:
                print("Skipping cURL login command because TERMHUB_TOKEN/TOKEN is already set.")
                return ""
            healthy_endpoints.append(endpoint)
            return LOGIN_RESPONSE

        curl_env = os.environ.copy()
        curl_env["API_URL"] = API_URL
        curl_env["token"] = token
        result = subprocess.run(
            command_for_shell(command),
            shell=True,
            cwd=BASE_DIR,
            env=curl_env,
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            healthy_endpoints.append(endpoint)
            return result.stdout
        else:
            print(f"Error executing: {redact_secrets(command)}", file = sys.stderr)
            print_process_failure("curl", result)
            unhealthy_endpoints.append(endpoint)
            return None
    except Exception as e:
        print(f"Exception running curl: {e}", file = sys.stderr)
        unhealthy_endpoints.append(endpoint)
        return None

def process_markdown(token):
    """Parses README.md, extracts curl commands and corresponding sample files."""
    if not os.path.exists(README_PATH):
        print("Error: README.md not found.")
        sys.exit(1)

    with open(README_PATH, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    sections = []
    current_section = {COMMANDS: [], FILES: []}
    in_section = False
    skip_sample_links = False

    for line in lines:
        if line.startswith("### ") and not in_section:
            current_section = {COMMANDS: [], FILES: []}
            in_section = True
            skip_sample_links = False
            continue

        if line.startswith("[Back to Top]") and in_section:
            in_section = False
            if current_section[COMMANDS]:
                sections.append(current_section)
            current_section = {COMMANDS: [], FILES: []}
            continue

        if in_section:
            if "auth/token" in line and "curl" in line:
                current_section[COMMANDS].append(LOGIN_COMMAND)
            elif line.startswith("curl -"):
                curl_command = line.strip().replace("$API_URL", API_URL)
                current_section[COMMANDS].append(curl_command)
            if skip_sample_links:
                continue
            if line.startswith("No payload sample"):
                skip_sample_links = True
                current_section[FILES] = []
            if current_section[COMMANDS] and "samples/" in line:
                file_matches = re.findall(r'`samples/([^`]+)`', line)
                for match in file_matches:
                    current_section[FILES].append(f"samples/{match}")

    if in_section and current_section[COMMANDS]:
        sections.append(current_section)

    return sections

def run_sections(sections):
    """Executes curl commands and updates corresponding sample files."""
    for section in sections:
        print(f"Processing section with {len(section[COMMANDS])} curl commands and {len(section[FILES])} sample files.")
        sample_index = 0
        for curl_command in section[COMMANDS]:
            if curl_command == LOGIN_COMMAND:
                endpoint = f"{API_URL.rstrip('/')}/auth/token"
            else:
                endpoint_match = re.search(r'\"(https?://[^\"]+)\"', curl_command)
                endpoint = endpoint_match.group(1) if endpoint_match else curl_command
            print(f"Running: {endpoint}")
            response = run_curl_command(curl_command, endpoint, token)
            if response and sample_index < len(section[FILES]):
                try:
                    jq_process = subprocess.run(["jq", "."], input = response, text = True, capture_output = True, check = True)
                    formatted_response = jq_process.stdout
                except subprocess.CalledProcessError:
                    print(f"Error processing JSON with jq: {redact_secrets(curl_command)}", file = sys.stderr)
                    formatted_response = response

                sample_path = os.path.join(BASE_DIR, section[FILES][sample_index])
                with open(sample_path, 'w', encoding='utf-8') as f:
                   f.write(formatted_response + "\n")
                print(f"Updated: {section[FILES][sample_index]}")
                sample_index += 1

def report_endpoints():
    """Print a health summary for all curl endpoints exercised in the run."""
    if unhealthy_endpoints:
      print("\nHealthy endpoints (total {}):".format(len(healthy_endpoints))) if healthy_endpoints else print("\nNo healthy endpoints found.")
      for endpoint in healthy_endpoints:
          print(endpoint)

      print("\nUnhealthy endpoints (total {}):".format(len(unhealthy_endpoints)))
      for endpoint in unhealthy_endpoints:
          print(endpoint)
    else:
      print("\nAll endpoints are healthy.")

if __name__ == "__main__":
    print(f"Using API_URL={API_URL}")
    check_jq()
    token = get_auth_token()
    sections = process_markdown(token)
    run_sections(sections)
    report_endpoints()

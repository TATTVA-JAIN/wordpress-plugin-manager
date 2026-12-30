
import subprocess
import sys
import re

CONTAINER = "wordpress-local-wordpress-1"

def run_wp(*args):
    return subprocess.run(
        [
            "docker", "exec", CONTAINER,
            "php", "-d", "memory_limit=512M",
            "/usr/local/bin/wp",
            "--allow-root",
            "--path=/var/www/html",
            *args
        ],
        capture_output=True,
        text=True
    )

print("\nWORDPRESS PLUGIN MANAGER")
print("1. Install and Activate Plugin")
print("2. Deactivate Plugin")
print("3. Delete Plugin")

choice = input("\nEnter your choice (1-3): ").strip()
plugin = input("Enter plugin slug: ").strip()

if not re.fullmatch(r"[a-zA-Z0-9_-]+", plugin):
    print("Invalid plugin slug.")
    sys.exit(1)

if choice not in ["1", "2", "3"]:
    print("Invalid choice.")
    sys.exit(1)

check = run_wp("plugin", "is-installed", plugin)

if choice == "1":

    if check.returncode == 0:
        print("Plugin is already installed.")
        active = run_wp("plugin", "is-active", plugin)

        if active.returncode == 0:
            print("Plugin is already active.")
            sys.exit(0)

        result = run_wp("plugin", "activate", plugin)

    else:
        result = run_wp("plugin", "install", plugin, "--activate")

elif choice == "2":

    if check.returncode != 0:
        print("Plugin is not installed.")
        sys.exit(1)

    result = run_wp("plugin", "deactivate", plugin)

elif choice == "3":

    if check.returncode != 0:
        print("Plugin is not installed.")
        sys.exit(1)

    confirm = input(
        f"Are you sure you want to delete {plugin}? (yes/no): "
    ).strip().lower()

    if confirm != "yes":
        print("Deletion cancelled.")
        sys.exit(0)

    result = run_wp("plugin", "delete", plugin)

if result.returncode == 0:
    print("\nOperation successful!")
    print(result.stdout)
else:
    print("\nOperation failed!")
    print(result.stderr)
    print(result.stdout)

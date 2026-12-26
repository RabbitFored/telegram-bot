from .core import logger
import sys
from .core import ProcessManager
from .core.shared import CONFIG
from .core import Translator
import os
import tempfile
from .core.internals import bot, web
import subprocess
import shutil
import yaml
if sys.version_info < (3, 11):
    logger.error(
        "Python 3.11+ is required (detected %s.%s). Bot quitting.",
        sys.version_info.major,
        sys.version_info.minor,
    )
    raise SystemExit(1)

# setting up processes
ProcessManager = ProcessManager()

# Initialize strings
default_language = CONFIG.settings["translation"]["default_language"]
lang_dir = CONFIG.settings["translation"]["dir"]

strings = Translator(dir=lang_dir, default_language=default_language)


#make temp dir
try:
    os.makedirs("/tmp/bot", exist_ok=True)
    tempfile.tempdir = "/tmp/bot"
    print("Directory created successfully")
except OSError as error:
    print(f"Directory can not be created, {error}")

# Install remote plugins only when explicitly opted in via env var for safety.
def _env_bool(name, default=False):
    val = os.environ.get(name)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "on"}


load_remote_plugins = _env_bool("LOAD_REMOTE_PLUGINS", default=False)
if load_remote_plugins and CONFIG.settings.get("plugins", {}).get("load_modules", False):
    plugins = CONFIG.settings.get("plugins", {})
    PLUGIN_DIR = plugins.get("dir", "bot/plugins")
    REPO_URL = list(plugins.get("repo", []))
    PLUGIN_LIST = list(plugins.get("include", []))
    if os.environ.get("plugin_repo"):
        REPO_URL.extend(os.environ["plugin_repo"].split(","))
    if os.environ.get("plugins"):
        PLUGIN_LIST.extend(os.environ["plugins"].split(","))
    with tempfile.TemporaryDirectory(prefix="plugins_") as temp_plugin_dir:
        for idx, REPO in enumerate(REPO_URL):
            REPO = REPO.strip()
            if not REPO:
                continue
            try:
                source = os.path.join(temp_plugin_dir, f"repo_{idx}")
                subprocess.run(["git", "clone", "--depth", "1", REPO, source], check=True)
                shutil.copytree(source, temp_plugin_dir, dirs_exist_ok=True)
                shutil.rmtree(source)
            except Exception as e:
                logger.error("Caught error while cloning %s: %s", REPO, e)

        for plugin in PLUGIN_LIST:
            plugin_name = plugin.strip().replace(".", "/")
            if not plugin_name or ".." in plugin_name.split("/"):
                continue
            source = os.path.join(temp_plugin_dir, plugin_name)
            destination = os.path.join(PLUGIN_DIR, plugin_name)
            if os.path.exists(source):
                shutil.copytree(source, destination, dirs_exist_ok=True)
            else:
                logger.info("Plugin %s not found", plugin_name)


# Install plugin requirements only when explicitly opted in via env var.
def find_requirements_files(root_dir):
    requirements_files = []
    for dirpath, _, filenames in os.walk(root_dir):
        if "config.yaml" in filenames:
            requirements_files.append(os.path.join(dirpath, "config.yaml"))
    return requirements_files


def load_packages_from_yaml(file_path):
    with open(file_path, "r") as file:
        config = yaml.safe_load(file) or {}
    return config.get("packages") or []


def install_packages(package_names):
    for package in package_names:
        try:
            logger.info("Installing plugin package %s...", package)
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        except subprocess.CalledProcessError as e:
            logger.error("Failed to install %s: %s", package, e)


if _env_bool("INSTALL_PLUGIN_PACKAGES", default=False):
    packages = []
    for cfile in find_requirements_files("bot/plugins/"):
        packages.extend(load_packages_from_yaml(cfile))
    if packages:
        install_packages(packages)
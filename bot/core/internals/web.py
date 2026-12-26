import os

from quart import Quart, jsonify, render_template

from ..shared import CONFIG

current_working_directory = os.getcwd()

web = Quart(__name__, template_folder=f"{current_working_directory}/public")


@web.route("/")
async def index():
    return await render_template("index.html")


@web.route("/health")
async def health():
    return jsonify(
        {
            "status": "ok",
            "app": CONFIG.settings.get("app_name", "tgbot"),
            "version": CONFIG.settings.get("app_version", "2.0.0"),
        }
    )
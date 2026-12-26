from . import CONFIG, bot, logger


if __name__ == "__main__":
    if CONFIG.enable_web:
        from . import web

        logger.info("Starting bot and web server on 0.0.0.0:%s", CONFIG.port)
        bot.start()
        CONFIG.me = bot.get_me()
        web.run("0.0.0.0", CONFIG.port, loop=bot.loop)
    else:
        logger.info("Starting bot (web server disabled)")
        bot.run()

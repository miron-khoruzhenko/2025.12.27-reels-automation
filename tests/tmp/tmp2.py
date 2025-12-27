from utils.logger import setup_logger

logger = setup_logger(name="main_logger")

def do_something_2():
    logger.info("Doing something in module_2")
    try:
        # Ваш код
        logger.debug("Task in module_2 is in progress...")
    except Exception as e:
        logger.error(f"Error in module_2: {e}")
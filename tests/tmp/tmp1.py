from utils.logger import setup_logger
from tmp2 import do_something_2

# Используем общий логгер
logger = setup_logger(name="main_logger")

def do_something():
    logger.info("Doing something in module_1")
    logger.debug("Task in module_1 is in progress...")
    logger.error(f"Error in module_1_1:")
    

    # do_something_2()
    try:
        # Ваш код
        logger.debug("Task in module_1 is in progress...")
    except Exception as e:
        logger.error(f"Error in module_1: {e}")
        
do_something()
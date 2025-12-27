import logging

# logging tutorial

# create logger
logger = logging.getLogger(__name__)

# set logging level
logger.setLevel(logging.DEBUG)

# create console handler and set level to debug
ch = logging.StreamHandler()
ch.setLevel(logging.DEBUG)


# create formatter
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# add formatter to ch
ch.setFormatter(formatter)

# add ch to logger
logger.addHandler(ch)

# 'application' code
logger.debug('debug message')
logger.info('info message')
logger.warning('warn message')
logger.error('error message')

# logging.basicConfig(level=logging.DEBUG)
# logger = logging.getLogger(__name__)
# logger.info('Hello world')
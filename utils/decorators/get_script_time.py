from functools import wraps
from datetime import datetime
from utils.logger import setup_logger

class TimingLogger:
  def __init__(self):
    self.logs = []
    self.logger = setup_logger()
  
  def log(self, message):
    self.logger.info(message)
    self.logs.append(message)
  
  def display_logs(self):
    self.logger.info("\nTiming logs:")
    self.logger.info("\n".join(self.logs))

# Создаем экземпляр для логов
logger_class = TimingLogger()


def time_it(func):
  @wraps(func)
  def time_it_wrapper(*args, **kwargs):
    # start_time = time.perf_counter()
    start_time = datetime.now()
    result = func(*args, **kwargs)
    end_time = datetime.now()
    
    total_time = end_time - start_time
    # first item in the args, ie `args[0]` is `self`
    # print(f'Function {func.__name__}{args} {kwargs} Took {total_time:.4f} seconds')
    logger_class.log(
      f'{total_time.total_seconds():.4f} seconds spent on the "{func.__name__}" function'
    )
    return result
  return time_it_wrapper
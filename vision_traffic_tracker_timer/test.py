import logging
import time

time_str = time.strftime('%Y-%m-%d--%H-%M', time.localtime(time.time()))
print(time_str)

logging.basicConfig(filename=f"{time_str}.log")
logging.getLogger().addHandler(logging.StreamHandler())

logging.debug("Logging in debug mode")
logging.info("Logging in info mode")
logging.warning("Logging in warning mode")
logging.critical("Logging in critical mode")

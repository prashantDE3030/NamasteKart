import logging
import os
from datetime import datetime

def setup_logger(log_dir="logs",log_file_prefix="namastekart_log"):
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    log_file = os.path.join(log_dir, f"{log_file_prefix}_{datetime.now().strftime('%Y-%m-%d')}.log")
    logger = logging.getLogger("NamasteKartLogger")
    logger.setLevel(logging.INFO)
    log_format = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(log_format)
    file_handler = logging.FileHandler(log_file,mode="a")
    file_handler.setFormatter(log_format)

    if not logger.hasHandlers():
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
    return logger

logger = setup_logger()
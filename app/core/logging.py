import logging
import sys
from app.core.config import settings

def setup_logging():
    logger = logging.getLogger("promanage")
    logger.setLevel(logging.DEBUG if settings.ENVIRONMENT == "local" else logging.INFO)
    
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    handler.setFormatter(formatter)
    
    if not logger.handlers:
        logger.addHandler(handler)
        
    return logger

logger = setup_logging()

import logging
def setup_logger(name):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    #FILE
    file_handler = logging.FileHandler('server.log')
    file_handler.setLevel(logging.INFO)

    #Console
    # console_handler = logging.StreamHandler()
    # console_handler.setLevel(logging.DEBUG)

    #Formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(level)s - %(message)s')
    file_handler.setFormatter(formatter)
    # console_handler.setFormatter(formatter)

    #Add_handlers
    logger.addHandler(file_handler)
    # logger.addHandler(console_handler)

    return logger
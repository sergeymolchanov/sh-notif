import threading

from lxmfbot import LXMFBot

import logging
logger = logging.getLogger(__name__)

class LXMFService:

    def __init__(self):
        self.bot = LXMFBot("CastleBOT")
        self.bot.received(self.on_receive)

    def run(self):
        self.thread = threading.Thread(target=self.bot.run)
        self.thread.start()

    def on_receive(self, msg):
        logger.info(f" Received message from {msg.sender}: {msg.content}")
        msg.reply(msg.content)

    def join(self):
        self.bot.stop_flag.set()
        self.thread.join()

    def send(self, text):
        self.bot.send('0817d263b86a782237d9f6042432b0e9', text, "state")
import threading
import logging
import time
from queue import Queue
from dataclasses import dataclass

import paho.mqtt.client as mqtt

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

@dataclass
class ReceivedMessage:
    topic: str
    message: str

class MQTTService:

    stopFlag = threading.Event()
    availableFlag = threading.Event()
    on_message_callback = None

    callback_queue = Queue()

    callback_thread = None

    config = None

    def __init__(self, config):
        self.config = config


    def run(self):
        self.thread = threading.Thread(target=self.loop)
        self.thread.start()
        self.callback_thread = threading.Thread(target=self.callback_consumer)
        self.callback_thread.start()

    def loop(self):
        logger.info("init")

        rc = -1
        while not self.stopFlag.is_set() and rc != mqtt.MQTT_ERR_SUCCESS:
            try:
                self.client = mqtt.Client()
                self.client.on_connect = self.on_connect
                self.client.on_disconnect = self.on_disconnect
                self.client.on_message = self.on_message

                self.client.reconnect_delay_set(min_delay=1, max_delay=3)
                self.client.username_pw_set(username=self.config["mqtt_user"], password=self.config["mqtt_password"])

                rc = self.client.connect(self.config["mqtt_address"], 1883, keepalive=3)
                if rc == mqtt.MQTT_ERR_SUCCESS:
                    self.client.loop_start()
            except:
                logger.exception("Connection failed")
                time.sleep(3)

    def callback_consumer(self):
        while not self.stopFlag.is_set():
            item = self.callback_queue.get()
            self.callback_queue.task_done()

            if self.on_message_callback:
                self.on_message_callback(item)


    def on_message(self, client, userdata, msg):
        self.callback_queue.put(ReceivedMessage(msg.topic, msg.payload.decode("utf-8")))

    def on_connect(self, client, userdata, flags, rc, properties = None):
        if rc == mqtt.MQTT_ERR_SUCCESS:
            logger.info("Connected")
            self.availableFlag.set()
            client.subscribe("/home/#")
        else:
            logger.info(f"Connect failed: {rc}")
            self.availableFlag.clear()

    def on_disconnect(self, client, userdata, rc, properties=None):
        if rc != 0:
            self.availableFlag.clear()
            logger.info("Unexpected disconnect. Reconnecting...")

    def join(self):
        self.stopFlag.set()
        self.callback_thread.join()
        self.client.loop_stop()
        self.thread.join()

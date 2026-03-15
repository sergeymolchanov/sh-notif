import threading
import logging
import time

import paho.mqtt.client as mqtt

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

class MQTTService:

    stopFlag = threading.Event()
    availableFlag = threading.Event()

    def run(self):
        self.thread = threading.Thread(target=self.loop)
        self.thread.start()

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
                self.client.username_pw_set(username="mols", password="Wtynehbjy17")

                rc = self.client.connect("192.168.243.17", 1883, keepalive=3)
                if rc == mqtt.MQTT_ERR_SUCCESS:
                    self.client.loop_start()
            except:
                logger.exception("Connection failed")
                time.sleep(3)


    def on_message(self, client, userdata, msg):
        logger.info(f"Received message: {msg.topic} {msg.payload}")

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
        self.client.loop_stop()
        self.thread.join()

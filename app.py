from lxmfservice import LXMFService
from mqttservice import MQTTService
from templates import MessageTemplates

import signal_listener
import logging
import json

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

with open("conf/config.json") as f:
    config = json.load(f)

templates = MessageTemplates()

lxmf = LXMFService()
lxmf.run()

mqtt = MQTTService(config)
mqtt.run()

topic_states = {}

def on_mqtt_message(value):
    if (not value.topic in topic_states) or (topic_states[value.topic] != value.message):
        print(f"Received {value.topic}: {value.message}")
        topic_states[value.topic] = value.message
        try:
            for message in templates.format(value.topic, value.message):
                lxmf.send(message)
        except:
            logger.exception("Message failed")

mqtt.on_message_callback = on_mqtt_message

signal_listener.wait_exit_signal()

print("stop mqtt")
mqtt.join()
print("stop lxmf")
lxmf.join()
print("stopped")
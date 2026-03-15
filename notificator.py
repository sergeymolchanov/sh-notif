from lxmfservice import LXMFService
from mqttservice import MQTTService

import time

lxmf = LXMFService()
lxmf.run()


mqtt = MQTTService()
mqtt.run()

time.sleep(100000)
print("stop")
mqtt.join()
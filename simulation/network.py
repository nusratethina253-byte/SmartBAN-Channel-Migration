
import config
from simulation.channel import Channel


class SensorNode:

    def __init__(self, node_id):
        self.node_id = node_id
        self.packets_sent = 0
        self.packets_received = 0


class SmartBANNetwork:

    def __init__(self):
        self.sensor_nodes = []
        self.channels = []

        for i in range(config.NUM_SENSOR_NODES):
            self.sensor_nodes.append(SensorNode(i + 1))

        for channel_id in config.AVAILABLE_CHANNELS:
            self.channels.append(Channel(channel_id))

        self.current_channel = self.channels[0]

    def get_current_channel(self):
        return self.current_channel

    def switch_channel(self, channel):
        self.current_channel = channel

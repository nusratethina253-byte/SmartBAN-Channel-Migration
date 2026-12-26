import random
import config


class BluetoothInterference:

    def __init__(self):

        self.random = random.Random(config.RANDOM_SEED)
        self.events = []

        self.generate_events()

    def generate_events(self):

        if not config.BLE_INTERFERENCE_ENABLED:
            return

        for second in range(config.SIMULATION_TIME):

            if (
                self.random.random()
                < config.BLE_EVENT_PROBABILITY
            ):

                duration = self.random.randint(
                    config.BLE_MIN_DURATION,
                    config.BLE_MAX_DURATION
                )

                affected_channels = self.random.sample(
                    config.AVAILABLE_CHANNELS, 2
                )

                power_dbm = self.random.uniform(
                    config.BLE_MIN_POWER_DBM,
                    config.BLE_MAX_POWER_DBM
                )

                power_mw = 10 ** (power_dbm / 10)

                self.events.append({
                    "start": second,
                    "end": second + duration,
                    "channels": affected_channels,
                    "power": power_mw
                })

    def get_interference(self, current_time, channel_id):

        total_interference = 0.0

        for event in self.events:

            if (
                event["start"] <= current_time < event["end"]
                and channel_id in event["channels"]
            ):

                total_interference += event["power"]

        return total_interference
import math
import config


class Channel:

    def __init__(self, channel_id):

        self.channel_id = channel_id

        self.interference = 0.0
        self.quality = 1.0

    def update_quality(self, interference_level):

        self.interference = interference_level

        # Retain a normalized quality indicator for compatibility.
        self.quality = (
            config.NOISE_POWER_MW /
            (config.NOISE_POWER_MW + self.interference)
        )

    def get_quality(self):

        return self.quality

    def get_interference(self):

        return self.interference

    def get_sir(self):

        if self.interference == 0:
            return float("inf")

        sir = (
            config.SIGNAL_POWER_MW /
            self.interference
        )

        return 10 * math.log10(sir)

    def get_sinr(self):

        denominator = (
            self.interference +
            config.NOISE_POWER_MW
        )

        sinr = (
            config.SIGNAL_POWER_MW /
            denominator
        )

        return 10 * math.log10(sinr)
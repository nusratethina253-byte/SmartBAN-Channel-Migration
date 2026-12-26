import config


class ThresholdMigration:

    def __init__(self, network, interference_model):

        self.network = network
        self.interference_model = interference_model

        self.switch_count = 0

    def make_decision(self, current_time):

        current_channel = self.network.get_current_channel()

        current_sinr = current_channel.get_sinr()

        if current_sinr >= config.SINR_THRESHOLD:
            return current_channel

        best_channel = current_channel
        best_sinr = current_sinr

        for channel in self.network.channels:

            sinr = channel.get_sinr()

            if sinr > best_sinr:

                best_sinr = sinr
                best_channel = channel

        if best_channel != current_channel:

            self.network.switch_channel(best_channel)
            self.switch_count += 1

        return self.network.get_current_channel()
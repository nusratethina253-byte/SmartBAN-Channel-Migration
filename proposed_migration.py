import config


class ProposedMigration:

    def __init__(self, network, interference_model):

        self.network = network
        self.interference_model = interference_model

        self.threshold = config.SINR_THRESHOLD
        self.hysteresis = config.HYSTERESIS_DB

        self.required_bad_checks = config.REQUIRED_BAD_CHECKS
        self.minimum_dwell_time = config.MINIMUM_DWELL_TIME

        self.smoothing_factor = config.SMOOTHING_FACTOR

        self.bad_checks = 0
        self.last_switch_time = None

        self.sinr_history = {}

        self.switch_count = 0

    def make_decision(self, current_time):

        # Update smoothed SINR measurements for all channels
        for channel in self.network.channels:

            channel_id = channel.channel_id

            measured_sinr = channel.get_sinr()

            if channel_id not in self.sinr_history:

                self.sinr_history[channel_id] = measured_sinr

            else:

                previous_sinr = self.sinr_history[channel_id]

                self.sinr_history[channel_id] = (
                    self.smoothing_factor * measured_sinr
                    + (1 - self.smoothing_factor) * previous_sinr
                )

        current_channel = self.network.get_current_channel()

        # Use instantaneous SINR to detect sudden interference
        current_sinr = current_channel.get_sinr()

        # Keep smoothed SINR for channel selection
        smoothed_current_sinr = self.sinr_history[
            current_channel.channel_id
        ]

        # Persistent poor-channel detection
        if current_sinr < self.threshold:

            self.bad_checks += 1

        else:

            self.bad_checks = 0

        if self.bad_checks < self.required_bad_checks:
            return current_channel

        # Minimum dwell time
        if self.last_switch_time is not None:

            if (
                current_time - self.last_switch_time
                < self.minimum_dwell_time
            ):

                return current_channel

        # Find the best alternative channel
        best_channel = current_channel
        best_sinr = smoothed_current_sinr

        for channel in self.network.channels:

            candidate_sinr = self.sinr_history[
                channel.channel_id
            ]

            if candidate_sinr > best_sinr:

                best_sinr = candidate_sinr
                best_channel = channel

        # Require an acceptable alternative and sufficient improvement
        if (
            best_channel != current_channel
            and best_sinr >= config.CANDIDATE_MIN_SINR
            and best_sinr - smoothed_current_sinr >= self.hysteresis
        ):

            self.network.switch_channel(best_channel)

            self.switch_count += 1
            self.last_switch_time = current_time
            self.bad_checks = 0

        return self.network.get_current_channel()
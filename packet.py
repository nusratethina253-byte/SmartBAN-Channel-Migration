import random
import math
import config


class PacketTransmission:

    def __init__(self, seed):

        self.random = random.Random(seed)

        self.last_attempts = 0
        self.first_attempt_failures = 0

        # Published TM1 PER model parameters
        self.a = 1818.7753
        self.g = 8.1808
        self.threshold_db = -0.3739

    def calculate_per(self, sinr_db):

        if sinr_db < self.threshold_db:
            return 1.0

        sinr_linear = 10 ** (sinr_db / 10)

        per = self.a * math.exp(
            -self.g * sinr_linear
        )

        return max(0.0, min(1.0, per))

    def transmit(self, channel):

        self.last_attempts = 0

        sinr_db = channel.get_sinr()

        per = self.calculate_per(sinr_db)

        # First transmission
        self.last_attempts += 1

        if self.random.random() >= per:
            return True

        self.first_attempt_failures += 1

        # One retransmission
        if config.MAX_RETRANSMISSIONS >= 1:

            self.last_attempts += 1

            if self.random.random() >= per:
                return True

        return False
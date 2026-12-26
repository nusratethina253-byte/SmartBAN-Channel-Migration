
class FixedChannel:

    def __init__(self, network):
        self.network = network

    def make_decision(self):
        # Always remain on the initial channel
        return self.network.get_current_channel()

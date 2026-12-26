# Network settings
NUM_SENSOR_NODES = 5

# Simulation settings
SIMULATION_TIME = 100
PACKET_INTERVAL = 0.1
MEASUREMENT_INTERVAL = 1.0

# Channels
AVAILABLE_CHANNELS = [1, 2, 3, 4, 5]

# Packet settings
PACKET_SIZE = 200                 # Bytes
PHY_DATA_RATE = 220_000           # bits per second
MAX_RETRANSMISSIONS = 1

# Desired signal and noise power
# All power values used in calculations are converted to mW.
SIGNAL_POWER_DBM = -70
NOISE_POWER_DBM = -100

SIGNAL_POWER_MW = 10 ** (SIGNAL_POWER_DBM / 10)
NOISE_POWER_MW = 10 ** (NOISE_POWER_DBM / 10)

# Bluetooth interference
BLE_INTERFERENCE_ENABLED = True
BLE_EVENT_PROBABILITY = 0.3
BLE_MIN_DURATION = 1
BLE_MAX_DURATION = 5

BLE_MIN_POWER_DBM = -85
BLE_MAX_POWER_DBM = -60

# Algorithm settings
SINR_THRESHOLD = 0.0
HYSTERESIS_DB = 1.0
REQUIRED_BAD_CHECKS = 2
MINIMUM_DWELL_TIME = 1
SMOOTHING_FACTOR = 0.8

# Switching delay assumption
SWITCHING_DELAY = 5.0             # milliseconds

# Packet transmission delay
PACKET_TRANSMISSION_DELAY = (
    PACKET_SIZE * 8 / PHY_DATA_RATE
) * 1000                           # milliseconds

# Reproducibility
RANDOM_SEED = 42

CANDIDATE_MIN_SINR = 5.0
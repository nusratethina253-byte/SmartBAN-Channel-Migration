import os
import csv
import matplotlib.pyplot as plt

import config
import statistics

from simulation.network import SmartBANNetwork
from simulation.interference import BluetoothInterference
from simulation.packet import PacketTransmission

from algorithms.fixed_channel import FixedChannel
from algorithms.threshold_migration import ThresholdMigration
from algorithms.proposed_migration import ProposedMigration


def run_simulation(algorithm_name, seed):

    config.RANDOM_SEED = seed

    network = SmartBANNetwork()
    interference_model = BluetoothInterference()
    packet_model = PacketTransmission(seed)

    if algorithm_name == "Fixed Channel":
        algorithm = FixedChannel(network)

    elif algorithm_name == "Threshold Migration":
        algorithm = ThresholdMigration(network, interference_model)

    else:
        algorithm = ProposedMigration(network, interference_model)

    sinr_samples = []

    packets_generated = 0
    packets_attempted = 0
    packets_received = 0
    packets_missed_during_switching = 0

    total_packet_delay = 0.0
    switching_interruption = 0.0

    simulation_time = config.SIMULATION_TIME
    measurement_interval = config.MEASUREMENT_INTERVAL

    total_steps = int(simulation_time / measurement_interval)

    packets_per_node = int(
        measurement_interval / config.PACKET_INTERVAL
    )

    # Time until which the network remains unavailable.
    switching_until = 0.0

    for step in range(total_steps):

        current_time = step * measurement_interval

        # Number of packets generated in this interval.
        generated_this_step = (
            len(network.sensor_nodes) * packets_per_node
        )

        packets_generated += generated_this_step

        # Update interference on every channel.
        for channel in network.channels:

            interference = interference_model.get_interference(
                current_time,
                channel.channel_id
            )

            channel.update_quality(interference)

        # If a previous channel switch is still in progress,
        # do not make another decision or transmit packets.
        if current_time < switching_until:

            packets_missed_during_switching += generated_this_step
            continue

        previous_channel = network.get_current_channel()

        # Make channel-selection decision.
        if algorithm_name == "Fixed Channel":
            selected_channel = algorithm.make_decision()
        else:
            selected_channel = algorithm.make_decision(current_time)

        switched = (
            previous_channel.channel_id
            != selected_channel.channel_id
        )

        # A channel switch interrupts the current interval.
        if switched:

            remaining_time = max(
                0.0,
                simulation_time - current_time
            )

            actual_interruption = min(
                config.SWITCHING_DELAY,
                remaining_time
            )

            switching_interruption += actual_interruption

            switching_until = (
                current_time + config.SWITCHING_DELAY
            )

            # Packets generated during this interval
            # cannot be transmitted.
            packets_missed_during_switching += generated_this_step

            continue

        # The network is operational in this interval.
        sinr_samples.append(selected_channel.get_sinr())

        # Transmit packets.
        for node in network.sensor_nodes:

            for _ in range(packets_per_node):

                packets_attempted += 1
                node.packets_sent += 1

                success = packet_model.transmit(selected_channel)

                if success:

                    packets_received += 1
                    node.packets_received += 1

                    packet_delay = (
                        packet_model.last_attempts
                        * config.PACKET_TRANSMISSION_DELAY
                    )

                    total_packet_delay += packet_delay

    # ==========================================
    # PERFORMANCE METRICS
    # ==========================================

    # PDR includes packets missed during switching.
    pdr = (
        packets_received / packets_generated * 100
        if packets_generated else 0
    )

    average_sinr = (
        statistics.mean(sinr_samples)
        if sinr_samples else 0
    )

    # Average transmission delay of successfully
    # delivered packets. Switching time is excluded.
    average_packet_delay = (
        total_packet_delay / packets_received
        if packets_received else 0
    )

    # First-attempt FER is calculated only for
    # packets that were actually transmitted.
    first_attempt_fer = (
        packet_model.first_attempt_failures
        / packets_attempted * 100
        if packets_attempted else 0
    )

    switch_count = getattr(
        algorithm, "switch_count", 0
    )

    network_availability = (
        (simulation_time - switching_interruption)
        / simulation_time * 100
        if simulation_time > 0 else 0
    )

    return (
        average_sinr,                       # 0
        pdr,                                # 1
        switch_count,                       # 2
        average_packet_delay,               # 3
        first_attempt_fer,                  # 4
        switching_interruption,             # 5
        network_availability,               # 6
        packets_generated,                  # 7
        packets_attempted,                  # 8
        packets_missed_during_switching      # 9
    )


# ==========================================
# RUN EXPERIMENTS
# ==========================================

algorithms = [
    "Fixed Channel",
    "Threshold Migration",
    "Proposed Migration"
]

results = {
    name: [] for name in algorithms
}

for seed in range(42, 52):

    print(f"\nRunning test with seed {seed}...")

    for algorithm_name in algorithms:

        metrics = run_simulation(
            algorithm_name,
            seed
        )

        results[algorithm_name].append(metrics)


# ==========================================
# FINAL RESULTS
# ==========================================

print("\n========== FINAL RESULTS (10 TESTS) ==========")

for algorithm_name in algorithms:

    data = results[algorithm_name]

    average_sinr = statistics.mean(r[0] for r in data)
    average_pdr = statistics.mean(r[1] for r in data)
    average_switches = statistics.mean(r[2] for r in data)
    average_packet_delay = statistics.mean(r[3] for r in data)
    average_fer = statistics.mean(r[4] for r in data)
    average_interruption = statistics.mean(r[5] for r in data)
    average_availability = statistics.mean(r[6] for r in data)
    average_generated = statistics.mean(r[7] for r in data)
    average_attempted = statistics.mean(r[8] for r in data)
    average_missed = statistics.mean(r[9] for r in data)

    print(f"\n--- {algorithm_name} ---")

    print(f"Average SINR: {average_sinr:.2f} dB")
    print(f"Packet Delivery Ratio: {average_pdr:.2f}%")
    print(f"First Attempt FER: {average_fer:.2f}%")
    print(f"Average channel switches: {average_switches:.2f}")
    print(f"Average packet transmission delay: {average_packet_delay:.4f} ms")
    print(f"Switching interruption: {average_interruption:.2f} seconds")
    print(f"Network availability: {average_availability:.2f}%")
    print(f"Average packets generated: {average_generated:.0f}")
    print(f"Average packets attempted: {average_attempted:.0f}")
    print(f"Average packets missed during switching: {average_missed:.0f}")


# ==========================================
# PER-SEED RESULTS
# ==========================================

print("\n========== PER-SEED RESULTS ==========")

print(
    f"{'Seed':<8}"
    f"{'Fixed PDR':<13}"
    f"{'Threshold PDR':<16}"
    f"{'Proposed PDR':<15}"
    f"{'Proposed Switches':<19}"
    f"{'Proposed Downtime':<19}"
    f"{'Proposed Missed':<17}"
)

for i, seed in enumerate(range(42, 52)):

    fixed = results["Fixed Channel"][i]
    threshold = results["Threshold Migration"][i]
    proposed = results["Proposed Migration"][i]

    print(
        f"{seed:<8}"
        f"{fixed[1]:<13.2f}"
        f"{threshold[1]:<16.2f}"
        f"{proposed[1]:<15.2f}"
        f"{proposed[2]:<19.2f}"
        f"{proposed[5]:<19.2f}"
        f"{proposed[9]:<17.0f}"
    )


# ==========================================
# MEAN AND STANDARD DEVIATION
# ==========================================

print("\n========== MEAN AND STANDARD DEVIATION ==========")

metrics = {
    "Average SINR (dB)": 0,
    "PDR (%)": 1,
    "Channel Switches": 2,
    "Average Packet Transmission Delay (ms)": 3,
    "First Attempt FER (%)": 4,
    "Switching Interruption (seconds)": 5,
    "Network Availability (%)": 6,
    "Packets Generated": 7,
    "Packets Attempted": 8,
    "Packets Missed During Switching": 9
}

for metric_name, index in metrics.items():

    print(f"\n--- {metric_name} ---")

    for algorithm_name in algorithms:

        values = [
            run[index]
            for run in results[algorithm_name]
        ]

        mean_value = statistics.mean(values)
        std_value = statistics.stdev(values)

        print(
            f"{algorithm_name}: "
            f"{mean_value:.3f} ± {std_value:.3f}"
        )


# ==========================================
# PROPOSED VS THRESHOLD
# ==========================================

print("\n========== PROPOSED VS THRESHOLD ==========")

pdr_differences = []

for i, seed in enumerate(range(42, 52)):

    threshold_pdr = results["Threshold Migration"][i][1]
    proposed_pdr = results["Proposed Migration"][i][1]

    difference = proposed_pdr - threshold_pdr

    pdr_differences.append(difference)

    print(
        f"Seed {seed}: "
        f"{difference:+.2f} percentage points"
    )

print(
    "\nAverage PDR difference: "
    f"{statistics.mean(pdr_differences):.2f} percentage points"
)

print(
    "Standard deviation of PDR difference: "
    f"{statistics.stdev(pdr_differences):.2f}"
)

print(
    "Worst proposed-vs-threshold PDR difference: "
    f"{min(pdr_differences):.2f} percentage points"
)

# ==========================================
# SAVE RESULTS AND GENERATE PLOTS
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

RESULTS_DIR = os.path.join(BASE_DIR, "results")
PLOTS_DIR = os.path.join(BASE_DIR, "plots")

os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(PLOTS_DIR, exist_ok=True)

# ==========================================
# SAVE PER-SEED RESULTS
# ==========================================

csv_path = os.path.join(
    RESULTS_DIR, "simulation_results.csv"
)

with open(csv_path, "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Seed",
        "Algorithm",
        "Average SINR (dB)",
        "PDR (%)",
        "Channel Switches",
        "Packet Delay (ms)",
        "First Attempt FER (%)",
        "Switching Interruption (s)",
        "Network Availability (%)",
        "Packets Generated",
        "Packets Attempted",
        "Packets Missed"
    ])

    for i, seed in enumerate(range(42, 52)):

        for algorithm_name in algorithms:

            writer.writerow([
                seed,
                algorithm_name,
                *results[algorithm_name][i]
            ])

# ==========================================
# SAVE MEAN AND STANDARD DEVIATION
# ==========================================

summary_path = os.path.join(
    RESULTS_DIR, "summary_results.csv"
)

with open(summary_path, "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Metric",
        "Algorithm",
        "Mean",
        "Standard Deviation"
    ])

    for metric_name, index in metrics.items():

        for algorithm_name in algorithms:

            values = [
                run[index]
                for run in results[algorithm_name]
            ]

            writer.writerow([
                metric_name,
                algorithm_name,
                statistics.mean(values),
                statistics.stdev(values)
            ])

# ==========================================
# GENERATE COMPARISON GRAPHS
# ==========================================

def save_comparison_plot(
    metric_index, title, ylabel, filename
):

    means = []
    deviations = []

    for algorithm_name in algorithms:

        values = [
            run[metric_index]
            for run in results[algorithm_name]
        ]

        means.append(statistics.mean(values))
        deviations.append(statistics.stdev(values))

    plt.figure(figsize=(9, 6))

    bars = plt.bar(
        algorithms,
        means,
        yerr=deviations,
        capsize=5
    )

    plt.title(title)
    plt.ylabel(ylabel)
    plt.xlabel("Migration Algorithm")

    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.gca().set_axisbelow(True)

    for bar, value in zip(bars, means):

        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() / 2,
            f"{value:.2f}",
            ha="center",
            va="center",
            fontweight="bold"
        )

    plt.tight_layout()

    plt.savefig(
        os.path.join(PLOTS_DIR, filename),
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


# Packet Delivery Ratio
save_comparison_plot(
    1,
    "Packet Delivery Ratio Comparison",
    "PDR (%)",
    "pdr_comparison.png"
)

# Channel Switches
save_comparison_plot(
    2,
    "Channel Switching Comparison",
    "Average Number of Switches",
    "switch_comparison.png"
)

# Network Availability
save_comparison_plot(
    6,
    "Network Availability Comparison",
    "Availability (%)",
    "availability_comparison.png"
)

# Average SINR
save_comparison_plot(
    0,
    "Average SINR Comparison",
    "SINR (dB)",
    "sinr_comparison.png"
)

# Frame Error Rate
save_comparison_plot(
    4,
    "First Attempt Frame Error Rate",
    "FER (%)",
    "fer_comparison.png"
)

# Switching Interruption
save_comparison_plot(
    5,
    "Switching Interruption Comparison",
    "Interruption (seconds)",
    "interruption_comparison.png"
)

# Packet Transmission Delay
save_comparison_plot(
    3,
    "Packet Transmission Delay Comparison",
    "Delay (ms)",
    "delay_comparison.png"
)

print("\nResults and plots saved successfully.")

print(f"Results folder: {RESULTS_DIR}")
print(f"Plots folder: {PLOTS_DIR}")
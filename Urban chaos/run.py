import os
import subprocess
import numpy as np
from generation.generate_xml import RouteXMLGenerator, EdgeXMLGenerator

# === CONFIGURATION ===
# CHANGED: Use "." because you are running the script FROM inside the folder
PROJECT_DIR = "."
OUTPUT_DIR = "Output"
NN_DIR = "NN"

# Ensure directories exist
for d in [OUTPUT_DIR, NN_DIR]:
    os.makedirs(d, exist_ok=True)


def run_command(command):
    process = subprocess.run(command, shell=True, capture_output=True, text=True)
    if process.returncode != 0:
        print(f" Warning: Command failed: {command}\n{process.stderr}")
    return process.returncode == 0


def create_static_files():
    """Generates the static Node and Detector files for the Urban Chaos Scenario."""

    # 1. NODES (With the Splitter/Roundabout node)
    nodes_xml = """<?xml version="1.0" encoding="UTF-8"?>
<nodes>
    <node id="J0" x="0.0" y="0.0" type="traffic_light"/>
    <node id="N_End" x="0.0" y="500.0" type="priority"/>
    <node id="N_Bridge" x="0.0" y="200.0" type="priority"/>
    <node id="S_End" x="0.0" y="-500.0" type="priority"/>
    <node id="W_End" x="-300.0" y="0.0" type="priority"/>
    <node id="E_Entry" x="150.0" y="0.0" type="priority"/> 
    <node id="S_Diversion" x="150.0" y="-300.0" type="priority"/>
    <node id="L1" x="200.0" y="0.0" type="priority"/>
    <node id="L2" x="200.0" y="100.0" type="priority"/>
    <node id="L3" x="300.0" y="100.0" type="priority"/>
    <node id="L4" x="300.0" y="0.0" type="priority"/>
</nodes>"""

    with open(f"{PROJECT_DIR}/chaos.nod.xml", "w") as f:
        f.write(nodes_xml)

    # 2. DETECTORS (The 8 specific locations)
    # Note: Updated file path to Output/detectors.xml (removed ../ since we are in root)
    add_xml = """<?xml version="1.0" encoding="UTF-8"?>
<additional>
    <busStop id="bus_stop_main" lane="main_out_S_0" startPos="20" endPos="40"/>
    <inductionLoop id="det_main_N_in" lane="main_bridge_0" pos="-50" freq="60" file="Output/detectors.xml"/>
    <inductionLoop id="det_main_S_in" lane="main_in_S_0" pos="-50" freq="60" file="Output/detectors.xml"/>
    <inductionLoop id="det_grid_W_in" lane="grid_in_W_0" pos="-50" freq="60" file="Output/detectors.xml"/>
    <inductionLoop id="det_loop_exit" lane="loop_to_grid_0" pos="-20" freq="60" file="Output/detectors.xml"/>
    <inductionLoop id="det_loop_circle" lane="loop_2_0" pos="50" freq="60" file="Output/detectors.xml"/>
    <inductionLoop id="det_loop_entry" lane="grid_to_loop_0" pos="-10" freq="60" file="Output/detectors.xml"/>
    <inductionLoop id="det_out_N" lane="main_out_N_0" pos="10" freq="60" file="Output/detectors.xml"/>
    <inductionLoop id="det_out_S" lane="main_out_S_0" pos="-10" freq="60" file="Output/detectors.xml"/>
</additional>"""

    with open(f"{PROJECT_DIR}/chaos.add.xml", "w") as f:
        f.write(add_xml)

    # 3. SUMOCFG
    sumocfg = """<?xml version="1.0" encoding="UTF-8"?>
<configuration>
    <input>
        <net-file value="chaos.net.xml"/>
        <route-files value="chaos.rou.xml"/>
        <additional-files value="chaos.add.xml"/>
    </input>
    <time>
        <begin value="0"/>
        <end value="3600"/>
        <step-length value="0.5"/>
    </time>
    <processing>
        <ignore-junction-blocker value="1"/>
        <collision.action value="warn"/>
    </processing>
    <report>
        <verbose value="true"/>
        <no-step-log value="true"/>
    </report>
</configuration>"""

    with open(f"{PROJECT_DIR}/chaos.sumocfg", "w") as f:
        f.write(sumocfg)

    print("✅ Static configuration files created.")


def main():
    TOTAL_ITERATIONS = 500  # Number of samples
    create_static_files()

    # Initial Edge Generation (Static for this scenario)
    edge_gen = EdgeXMLGenerator(output_file=f"{PROJECT_DIR}/chaos.edg.xml")
    edge_gen.generate_xml()

    print("Building Network (including Roundabout guessing)...")
    # Updated paths to use PROJECT_DIR (.)
    run_command(
        f"netconvert --node-files {PROJECT_DIR}/chaos.nod.xml --edge-files {PROJECT_DIR}/chaos.edg.xml --output-file {PROJECT_DIR}/chaos.net.xml --tls.join --tls.guess --tls.default-type actuated --roundabouts.guess")

    print(f"\nStarting Monte Carlo Simulation: {TOTAL_ITERATIONS} iterations")

    for i in range(1, TOTAL_ITERATIONS + 1):
        # 1. Random Sampling of Chaos Parameters
        taxi_rate = np.random.randint(20, 150)  # Chaos source 1
        cruiser_rate = np.random.randint(50, 300)  # Chaos source 2
        main_rate = np.random.randint(800, 2000)  # Main load

        # 2. Generate Route File
        route_gen = RouteXMLGenerator(
            taxi_rate=taxi_rate,
            cruiser_rate=cruiser_rate,
            main_rate=main_rate,
            output_file=f"{PROJECT_DIR}/chaos.rou.xml"
        )
        route_gen.generate_xml()

        # 3. Run SUMO
        seed = np.random.randint(0, 999999)
        print(f"▶ Iteration {i}/{TOTAL_ITERATIONS} | Taxis: {taxi_rate}, Cruisers: {cruiser_rate}, Main: {main_rate}")

        # Updated SUMO command to point to local file
        sumo_cmd = f'sumo -c "{PROJECT_DIR}/chaos.sumocfg" --seed {seed} --no-warnings'
        if not run_command(sumo_cmd):
            continue

        # 4. Extract Data
        # Updated extract command to point to local folders
        extract_cmd = (
            f'python Analysis/extract_info.py '
            f'--detectors Output/detectors.xml '
            f'--out {NN_DIR}/chaos_dataset.csv '
            f'--sim-id run_{i} '
            f'--taxi-rate {taxi_rate} --cruiser-rate {cruiser_rate} --main-rate {main_rate}'
        )
        run_command(extract_cmd)

    print("\n✅ All iterations complete. Dataset saved to NN/chaos_dataset.csv")


if __name__ == "__main__":
    main()
import os
import subprocess
import shutil
import numpy as np
from generation.generate_xml import RouteXMLGenerator, EdgeXMLGenerator


def run_command(command):
    """Run a shell command and return True if it succeeds."""
    process = subprocess.run(command, shell=True, capture_output=True, text=True)
    if process.returncode != 0:
        print(f" Warning: Command failed:\n{command}\nError:\n{process.stderr}")
    return process.returncode == 0


def generate_new_routes(mainline_flow, rampline_flow, routes_file="ramp/ramp.rou.xml"):
    """Generate a route XML file for given flow rates."""
    generator = RouteXMLGenerator(
        mainline_vehs_per_hour=int(mainline_flow),
        rampline_vehs_per_hour=int(rampline_flow),
        output_file=routes_file
    )
    generator.generate_xml()
    return routes_file


def generate_new_edges(highway_speed, ramp_speed, edges_file="ramp/ramp.edg.xml"):
    """Generate an edge XML file for given speeds."""
    edge_generator = EdgeXMLGenerator(
        highway_speed=float(highway_speed),
        ramp_speed=float(ramp_speed),
        output_file=edges_file
    )
    edge_generator.generate_xml()
    return edges_file


def main():
    # === SIMULATION CONFIGURATION ===
    TOTAL_ITERATIONS = 3000  # How many unique scenarios to generate

    print(f"Starting Random Sampling Simulation: {TOTAL_ITERATIONS} iterations")
    print("Each iteration will have unique, continuous parameters and a random seed.\n")

    # === Main Loop (Monte Carlo Sampling) ===
    for i in range(1, TOTAL_ITERATIONS + 1):

        # 1. Generate RANDOM Continuous Parameters
        # These are not fixed steps anymore. They are float values.
        # Highway: 90 km/h (25m/s) to 153 km/h (42.5m/s)
        highway_speed = np.random.uniform(25.0, 40.0)

        # Ramp: 54 km/h (15m/s) to 117 km/h (32.5m/s)
        # We ensure Ramp is always slower than Highway
        ramp_speed = np.random.uniform(15.0, min(32.5, highway_speed - 5.0))

        # Flows: Critical breakdown range
        mainline_flow = np.random.randint(1500, 4600)
        rampline_flow = np.random.randint(200, 1300)

        # 2. Print Status
        params_str = (f"H_Speed: {highway_speed:.2f} | R_Speed: {ramp_speed:.2f} | "
                      f"Main_Flow: {mainline_flow} | Ramp_Flow: {rampline_flow}")
        print(f"\n▶ Iteration {i}/{TOTAL_ITERATIONS} | {params_str}")
        print("=" * 70)

        # 3. Generate XML files
        print(" Generating unique scenario files...")
        generate_new_edges(highway_speed, ramp_speed)
        generate_new_routes(mainline_flow, rampline_flow)

        # 4. Run SUMO simulation (headless) with RANDOM SEED
        print(" Running SUMO simulation...")

        # Generate a random seed for this run to ensure physical variance
        current_seed = np.random.randint(0, 999999)

        sumo_cmd = (
            'sumo -c "ramp/ramp.sumocfg" '
            f'--seed {current_seed} '  
            '--summary-output "Output/summary.xml" '
            '--tripinfo-output "Output/tripinfo.xml" '
            '--edgedata-output "Output/edgeData.xml"'
        )

        if not run_command(sumo_cmd):
            print(" SUMO simulation failed; skipping this iteration.")
            continue

        # 5. Run analysis scripts
        print(" Running analysis scripts...")
        analysis_scripts = [
            "Analysis/edgedata_analysis.py",
            "Analysis/summary_analysis.py",
            "Analysis/tripinfo_analysis.py",
            "Analysis/extract_info.py"  # Appends to NN/sim_summary_min.csv
        ]

        for script in analysis_scripts:
            if not run_command(f'python "{script}"'):
                print(f" Analysis script {script} failed, continuing...")

        print(f"Completed iteration {i}/{TOTAL_ITERATIONS}")

    print("\n All iterations complete! Data saved to NN/sim_summary_min.csv")


if __name__ == "__main__":
    main()
import os
import subprocess
import numpy as np
from urban_routes_generator import generate_urban_routes 

def run_command(command):
    subprocess.run(command, shell=True, check=True)

def main():
    # 1. Setup Folders
    if not os.path.exists("Urban_Results"):
        os.makedirs("Urban_Results")
        
    # 2. Run the Network Builder ONCE (if not exists)
    if not os.path.exists("urban.net.xml"):
        print("Building Urban Network...")
        subprocess.run("python build_urban_scenario.py", shell=True)

    # 3. Define Simulation Loop (Monte Carlo)
    TOTAL_ITERATIONS = 1000
    
    print(f"Starting Urban Simulation: {TOTAL_ITERATIONS} runs...")

    for i in range(1, TOTAL_ITERATIONS + 1):
        # === RANDOM PARAMETERS ===
        # Traffic Light triggers
        side_street_flow = np.random.randint(10, 300)   # Rare vs Frequent side cars
        pedestrian_flow = np.random.randint(5, 100)     # Pedestrians pressing buttons
        
        # Main road load
        main_flow = np.random.randint(500, 3000)
        
        # Disturbance (Parallel Parking)
        parking_demand = np.random.randint(0, 50)       # Cars blocking bus lane to park

        print(f"Iter {i}: Main {main_flow} | Side {side_street_flow} | Ped {pedestrian_flow} | Park {parking_demand}")

        # 4. Generate Routes
        generate_urban_routes(main_flow, side_street_flow, pedestrian_flow, parking_demand, "urban.rou.xml")

        # 5. Run SUMO
        # We tell SUMO to save detector data to "urban_detectors.xml"
        seed = np.random.randint(0, 999999)
        
        # NOTE: We added --additional-files urban.add.xml explicitly here
        cmd = (f'sumo -n urban.net.xml -r urban.rou.xml -a urban.add.xml '
               f'--seed {seed} '
               f'--summary-output Urban_Results/summary_{i}.xml '
               f'--edgedata-output Urban_Results/edge_{i}.xml')
        
        # SUMO writes the detector output to whatever filename is inside urban.add.xml
        # In build_urban_network.py, we set file="urban_detectors.xml", so we use that.
        
        try:
            run_command(cmd)
        except subprocess.CalledProcessError:
            print("Simulation failed, skipping...")
            continue
            
        # 6. EXTRACT DATA (Crucial Step)
        # We run the extractor and append to 'urban_dataset.csv'
        print("Extracting data...")
        extract_cmd = (f'python extract_urban_data.py '
                       f'--rou urban.rou.xml '
                       f'--det urban_detectors.xml '
                       f'--out urban_dataset.csv')
        
        run_command(extract_cmd)
if __name__ == "__main__":
    main()

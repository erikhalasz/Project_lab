import argparse
import csv
import os
import xml.etree.ElementTree as ET
from statistics import mean

def get_simulation_inputs(route_file):
    """
    Reads the .rou.xml file to find exactly how many cars/pedestrians were generated.
    """
    if not os.path.exists(route_file):
        return 0, 0, 0, 0

    tree = ET.parse(route_file)
    root = tree.getroot()

    main_flow = 0
    side_flow = 0
    ped_count = 0
    parking_count = 0

    # 1. Read Flows (Main & Side)
    for flow in root.findall('flow'):
        fid = flow.get('id')
        vph = float(flow.get('vehsPerHour', 0))
        
        if 'main_stream' in fid:
            main_flow = vph
        elif 'side_stream' in fid:
            side_flow = vph

    # 2. Count Pedestrians (Persons)
    ped_count = len(root.findall('person'))

    # 3. Count Parking Cars
    # We look for vehicles with ID starting with 'parking_car'
    for veh in root.findall('vehicle'):
        if 'parking_car' in veh.get('id', ''):
            parking_count += 1

    return main_flow, side_flow, ped_count, parking_count

def get_detector_outputs(detector_file):
    """
    Reads the loop detector output to get speeds at specific locations.
    """
    if not os.path.exists(detector_file):
        return {}

    tree = ET.parse(detector_file)
    root = tree.getroot()

    # Dictionary to hold lists of speeds for each location
    data = {
        'speed_minus_200': [],
        'speed_plus_200': [],
        'speed_plus_400': [],
        'speed_plus_600': [],
        'speed_side': [] # Side street speed
    }

    for interval in root.findall('interval'):
        det_id = interval.get('id')
        speed = float(interval.get('speed', -1))
        
        # Filter out invalid readings (-1 means no cars passed)
        if speed < 0: continue

        if 'det_main_minus200' in det_id: data['speed_minus_200'].append(speed)
        elif 'det_main_plus200' in det_id: data['speed_plus_200'].append(speed)
        elif 'det_main_plus400' in det_id: data['speed_plus_400'].append(speed)
        elif 'det_main_plus600' in det_id: data['speed_plus_600'].append(speed)
        elif 'det_side' in det_id:        data['speed_side'].append(speed)

    # Calculate averages
    results = {}
    for key, speeds in data.items():
        results[key] = mean(speeds) if speeds else 0.0
    
    return results

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--rou', required=True)
    parser.add_argument('--det', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    # 1. Get Inputs
    main, side, ped, park = get_simulation_inputs(args.rou)

    # 2. Get Outputs
    outputs = get_detector_outputs(args.det)

    # 3. Construct Row
    row = {
        'main_flow': main,
        'side_flow': side,
        'pedestrians': ped,
        'parking_demand': park,
        'speed_minus_200': outputs.get('speed_minus_200', 0),
        'speed_plus_200':  outputs.get('speed_plus_200', 0),
        'speed_plus_400':  outputs.get('speed_plus_400', 0),
        'speed_plus_600':  outputs.get('speed_plus_600', 0),
        'speed_side':      outputs.get('speed_side', 0)
    }

    # 4. Write/Append to CSV
    file_exists = os.path.exists(args.out)
    with open(args.out, 'a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)

if __name__ == "__main__":
    main()

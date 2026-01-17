import argparse
import csv
import os
import xml.etree.ElementTree as ET
from statistics import mean


def extract_detector_data(detector_path):
    """
    Parses output detectors.xml for the Urban Chaos Scenario.
    Extracts Flow, Speed, and Occupancy for the 8 key detectors.
    """
    if not os.path.exists(detector_path):
        print(f"Warning: Detector file not found at {detector_path}")
        return {}

    try:
        tree = ET.parse(detector_path)
        root = tree.getroot()
    except ET.ParseError:
        print(f"Warning: Could not parse XML at {detector_path}")
        return {}

    # Define the specific detectors we want to track
    target_ids = [
        "det_main_N_in",  # Main Arterial North Input
        "det_main_S_in",  # Main Arterial South Input
        "det_grid_W_in",  # Grid West Input
        "det_loop_exit",  # Leaving the loop
        "det_loop_circle",  # Inside the loop (congestion monitor)
        "det_loop_entry",  # Entering the loop (The Taxi Stop Zone)
        "det_out_N",  # Leaving North
        "det_out_S"  # Leaving South
    ]

    # Initialize storage
    data_buckets = {tid: {'speed': [], 'flow': [], 'occupancy': []} for tid in target_ids}

    for interval in root.findall('interval'):
        det_id = interval.get('id')
        if det_id in data_buckets:
            # SUMO outputs -1 for speed if no cars; we treat as 0 or ignore based on logic
            speed = float(interval.get('speed', -1))
            flow = float(interval.get('nVehContrib', 0))
            occ = float(interval.get('occupancy', 0))

            if speed >= 0:
                data_buckets[det_id]['speed'].append(speed)
            data_buckets[det_id]['flow'].append(flow)
            data_buckets[det_id]['occupancy'].append(occ)

    # Calculate Averages/Sums per detector
    results = {}
    for tid in target_ids:
        # Average Speed
        if data_buckets[tid]['speed']:
            results[f'{tid}_speed'] = mean(data_buckets[tid]['speed'])
        else:
            results[f'{tid}_speed'] = 0.0

        # Average Flow (per interval)
        if data_buckets[tid]['flow']:
            results[f'{tid}_flow'] = mean(data_buckets[tid]['flow'])
        else:
            results[f'{tid}_flow'] = 0.0

        # Average Occupancy
        if data_buckets[tid]['occupancy']:
            results[f'{tid}_occupancy'] = mean(data_buckets[tid]['occupancy'])
        else:
            results[f'{tid}_occupancy'] = 0.0

    return results


def write_row(out_path, row):
    # Ensure directory exists
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    file_exists = os.path.exists(out_path)

    # If file doesn't exist, create it with header
    if not file_exists:
        header = list(row.keys())
        with open(out_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=header)
            writer.writeheader()
            writer.writerow(row)
        return

    # If file exists, check for new columns (in case we added features)
    with open(out_path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        existing_fieldnames = reader.fieldnames or []
        existing_rows = list(reader)

    new_fields = [k for k in row.keys() if k not in existing_fieldnames]
    merged_fields = existing_fieldnames + new_fields

    with open(out_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=merged_fields)
        writer.writeheader()
        for r in existing_rows:
            writer.writerow({k: r.get(k, '') for k in merged_fields})
        writer.writerow({k: row.get(k, '') for k in merged_fields})


def main():
    parser = argparse.ArgumentParser()
    # Defaults are set relative to the Current Working Directory (CWD) where you run python from
    parser.add_argument('--detectors', default='Output/detectors.xml')
    parser.add_argument('--out', default='NN/chaos_dataset.csv')
    parser.add_argument('--sim-id', default=None)
    # Inputs (Parameters used for this run)
    parser.add_argument('--taxi-rate', type=float, default=0)
    parser.add_argument('--cruiser-rate', type=float, default=0)
    parser.add_argument('--main-rate', type=float, default=0)
    args = parser.parse_args()

    # REMOVED: os.path.join(base_dir, ...) logic.
    # We now trust the paths passed from run.py.
    det_path = args.detectors
    out_path = args.out

    # Extract detector stats
    det_stats = extract_detector_data(det_path)

    if not det_stats:
        print("Warning: No data extracted from detectors.")
        return

    row = {
        'sim_id': args.sim_id,
        'input_taxi_rate': args.taxi_rate,
        'input_cruiser_rate': args.cruiser_rate,
        'input_main_rate': args.main_rate,
        **det_stats
    }

    write_row(out_path, row)
    print(f'✅ Appended row to {out_path}')


if __name__ == '__main__':
    main()
import random

def generate_urban_routes(main_flow, side_flow, ped_flow, parking_demand, output_file="urban.rou.xml"):
    with open(output_file, "w") as f:
        f.write("""<routes>
    <vType id="car" accel="2.6" decel="4.5" length="5.0" maxSpeed="50.0"/>
    <vType id="bus" accel="1.2" decel="3.5" length="12.0" maxSpeed="30.0" vClass="bus"/>
    <vType id="bicycle" length="2.0" maxSpeed="6.0" vClass="bicycle"/>
    <vType id="taxi" accel="2.6" decel="4.5" length="5.0" maxSpeed="50.0" vClass="taxi"/>
    
    <flow id="main_stream" type="car" begin="0" end="3600" vehsPerHour="{}" departLane="best">
        <route edges="main_in main_out"/>
    </flow>
    
    <flow id="side_stream" type="car" begin="0" end="3600" vehsPerHour="{}" departLane="best">
        <route edges="side_in main_out"/>
    </flow>
    
    <flow id="bus_stream" type="bus" begin="0" end="3600" vehsPerHour="10" departLane="1">
        <route edges="main_in main_out"/>
    </flow>
    <flow id="bike_stream" type="bicycle" begin="0" end="3600" vehsPerHour="30" departLane="1">
        <route edges="main_in main_out"/>
    </flow>

    <flow id="taxi_stream" type="taxi" begin="0" end="3600" vehsPerHour="15" departLane="1">
        <route edges="main_in main_out"/>
    </flow>
""".format(main_flow, side_flow))

        events = []

        # Pedestrians: Walk from Side Street to Main Pavement
        # SUMO automatically puts them on the sidewalk (Lane 0)
        for i in range(int(ped_flow)):
            depart = random.randint(0, 3600)
            xml_str = f'    <person id="ped_{i}" depart="{depart}">\n        <walk from="side_in" to="main_out" arrivalPos="50"/>\n    </person>'
            events.append((depart, xml_str))

        # Parking Cars: Use type 'taxi' so they can enter Lane 1 to reach the parking
        for i in range(int(parking_demand)):
            depart = random.randint(0, 3500)
            xml_str = f'    <vehicle id="parking_car_{i}" type="taxi" depart="{depart}">\n        <route edges="main_in main_out"/>\n        <stop parkingArea="parking_main" duration="600"/>\n    </vehicle>'
            events.append((depart, xml_str))

        events.sort(key=lambda x: x[0])
        for _, xml_str in events:
            f.write(xml_str + "\n")

        f.write("</routes>")

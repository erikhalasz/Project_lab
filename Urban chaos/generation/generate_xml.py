import xml.etree.ElementTree as ET
from xml.dom import minidom


class EdgeXMLGenerator:
    """
    Generates the Urban Chaos edge network.
    Note: The topology is mostly static in this scenario, but we keep this class
    to maintain your project structure and allow for future speed modifications.
    """

    def __init__(self, output_file: str = "chaos.edg.xml"):
        self.output_file = output_file

        # Speeds
        self.s_main = "13.89"  # 50 km/h
        self.s_grid = "8.33"  # 30 km/h
        self.s_div = "11.11"  # 40 km/h

        self.edges = [
            # --- North-South Arterial ---
            {"id": "main_in_N_1", "from": "N_End", "to": "N_Bridge", "priority": "3", "numLanes": "2",
             "speed": self.s_main},
            {"id": "main_bridge", "from": "N_Bridge", "to": "J0", "priority": "3", "numLanes": "2",
             "speed": self.s_main},
            {"id": "main_out_N", "from": "J0", "to": "N_End", "priority": "3", "numLanes": "2", "speed": self.s_main},
            {"id": "main_in_S", "from": "S_End", "to": "J0", "priority": "3", "numLanes": "2", "speed": self.s_main},
            {"id": "main_out_S", "from": "J0", "to": "S_End", "priority": "3", "numLanes": "2", "speed": self.s_main},

            # --- East-West Grid ---
            {"id": "grid_in_W", "from": "W_End", "to": "J0", "priority": "2", "numLanes": "1", "speed": self.s_grid},
            {"id": "grid_out_W", "from": "J0", "to": "W_End", "priority": "2", "numLanes": "1", "speed": self.s_grid},

            # --- Connection to Splitter/Roundabout ---
            {"id": "grid_to_loop", "from": "J0", "to": "E_Entry", "priority": "2", "numLanes": "1",
             "speed": self.s_grid},
            {"id": "loop_to_grid", "from": "E_Entry", "to": "J0", "priority": "2", "numLanes": "1",
             "speed": self.s_grid},

            # --- South Diversion Edge ---
            {"id": "divert_south", "from": "E_Entry", "to": "S_Diversion", "priority": "2", "numLanes": "1",
             "speed": self.s_div},

            # --- The Square Loop Edges ---
            {"id": "loop_1", "from": "E_Entry", "to": "L1", "priority": "1", "numLanes": "1", "speed": self.s_grid},
            {"id": "loop_2", "from": "L1", "to": "L2", "priority": "1", "numLanes": "1", "speed": self.s_grid},
            {"id": "loop_3", "from": "L2", "to": "L3", "priority": "1", "numLanes": "1", "speed": self.s_grid},
            {"id": "loop_4", "from": "L3", "to": "L4", "priority": "1", "numLanes": "1", "speed": self.s_grid},
            {"id": "loop_5", "from": "L4", "to": "L1", "priority": "1", "numLanes": "1", "speed": self.s_grid},
            {"id": "loop_exit", "from": "L1", "to": "E_Entry", "priority": "1", "numLanes": "1", "speed": self.s_grid}
        ]

    def generate_xml(self):
        edges_root = ET.Element("edges")
        for attrs in self.edges:
            ET.SubElement(edges_root, "edge", attrs)

        xml_str = minidom.parseString(ET.tostring(edges_root, encoding="utf-8")).toprettyxml(indent="  ")
        with open(self.output_file, "w", encoding="utf-8") as f:
            f.write(xml_str)
        print(f"✅ Generated {self.output_file}")


class RouteXMLGenerator:
    """
    Generates dynamic flows for the Chaos scenario.
    """

    def __init__(self, taxi_rate: int, cruiser_rate: int, main_rate: int, output_file: str = "chaos.rou.xml"):
        self.taxi_rate = taxi_rate
        self.cruiser_rate = cruiser_rate
        self.main_rate = main_rate
        self.output_file = output_file

    def generate_xml(self):
        routes = ET.Element("routes")

        # --- VTypes ---
        ET.SubElement(routes, "vType", id="car", accel="2.5", decel="4.5", length="5.0", maxSpeed="50", sigma="0.5")
        ET.SubElement(routes, "vType", id="taxi", vClass="taxi", accel="3.0", decel="5.0", length="5.0", sigma="0.9",
                      speedFactor="1.2")
        ET.SubElement(routes, "vType", id="tourist", vClass="passenger", length="4.5", color="0,255,255",
                      speedFactor="0.6", sigma="0.5")
        ET.SubElement(routes, "vType", id="ambulance", vClass="emergency", guiShape="emergency", speedFactor="1.5",
                      sigma="0.0")

        # --- Flows ---

        # 1. Taxis (Stop randomly to cause chaos)
        taxi_flow = ET.SubElement(routes, "flow", id="taxi_flow", type="taxi", begin="0", end="3600",
                                  vehsPerHour=str(self.taxi_rate))
        ET.SubElement(taxi_flow, "route", edges="grid_in_W grid_to_loop loop_1 loop_exit loop_to_grid grid_out_W")
        # The Random Stop
        ET.SubElement(taxi_flow, "stop", lane="grid_to_loop_0", duration="20", triggered="false")

        # 2. Cruisers (Tourists circling)
        cruiser_flow = ET.SubElement(routes, "flow", id="cruiser_flow", type="tourist", begin="0", end="3600",
                                     vehsPerHour=str(self.cruiser_rate))
        ET.SubElement(cruiser_flow, "route",
                      edges="main_in_N_1 main_bridge grid_to_loop loop_1 loop_2 loop_3 loop_4 loop_5 loop_2 loop_3 loop_4 loop_5 loop_exit loop_to_grid grid_out_W")

        # 3. Diverters (New South Way)
        divert_flow = ET.SubElement(routes, "flow", id="divert_flow", type="car", begin="0", end="3600",
                                    vehsPerHour="300", color="255,0,0")
        ET.SubElement(divert_flow, "route", edges="grid_in_W grid_to_loop divert_south")

        # 4. Main Traffic
        main_flow = ET.SubElement(routes, "flow", id="main_traffic", type="car", begin="0", end="3600",
                                  vehsPerHour=str(self.main_rate))
        ET.SubElement(main_flow, "route", edges="main_in_N_1 main_bridge main_out_S")

        # 5. Pedestrians (Static high volume for friction)
        peds_n = ET.SubElement(routes, "personFlow", id="peds_north", begin="0", end="3600", personsPerHour="80")
        ET.SubElement(peds_n, "walk", **{"from": "main_in_N_1", "to": "grid_out_W"})

        peds_s = ET.SubElement(routes, "personFlow", id="peds_south", begin="0", end="3600", personsPerHour="80")
        ET.SubElement(peds_s, "walk", **{"from": "main_in_S", "to": "grid_to_loop"})

        xml_str = minidom.parseString(ET.tostring(routes, encoding="utf-8")).toprettyxml(indent="  ")
        with open(self.output_file, "w", encoding="utf-8") as f:
            f.write(xml_str)
        print(f"✅ Generated {self.output_file}")
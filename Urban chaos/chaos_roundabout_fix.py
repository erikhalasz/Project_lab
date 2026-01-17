import os
import subprocess

def write_file(filename, content):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content.strip())
    print(f"✅ Created {filename}")

# --- 1. NODES ---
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
</nodes>
"""

# --- 2. EDGES ---
edges_xml = """<?xml version="1.0" encoding="UTF-8"?>
<edges>
    <edge id="main_in_N_1" from="N_End" to="N_Bridge" priority="3" numLanes="2" speed="13.89"/>
    <edge id="main_bridge" from="N_Bridge" to="J0" priority="3" numLanes="2" speed="13.89"/>
    <edge id="main_out_N" from="J0" to="N_End" priority="3" numLanes="2" speed="13.89"/>
    
    <edge id="main_in_S" from="S_End" to="J0" priority="3" numLanes="2" speed="13.89"/>
    <edge id="main_out_S" from="J0" to="S_End" priority="3" numLanes="2" speed="13.89"/>

    <edge id="grid_in_W" from="W_End" to="J0" priority="2" numLanes="1" speed="8.33"/>
    <edge id="grid_out_W" from="J0" to="W_End" priority="2" numLanes="1" speed="8.33"/>
    
    <edge id="grid_to_loop" from="J0" to="E_Entry" priority="2" numLanes="1" speed="8.33"/>
    <edge id="loop_to_grid" from="E_Entry" to="J0" priority="2" numLanes="1" speed="8.33"/>

    <edge id="divert_south" from="E_Entry" to="S_Diversion" priority="2" numLanes="1" speed="11.11"/>

    <edge id="loop_1" from="E_Entry" to="L1" priority="1" numLanes="1" speed="8.33"/> <edge id="loop_2" from="L1" to="L2" priority="1" numLanes="1" speed="8.33"/>
    <edge id="loop_3" from="L2" to="L3" priority="1" numLanes="1" speed="8.33"/>
    <edge id="loop_4" from="L3" to="L4" priority="1" numLanes="1" speed="8.33"/>
    <edge id="loop_5" from="L4" to="L1" priority="1" numLanes="1" speed="8.33"/> <edge id="loop_exit" from="L1" to="E_Entry" priority="1" numLanes="1" speed="8.33"/> </edges>
"""

# --- 3. ADDITIONAL ---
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
</additional>
"""

# --- 4. ROUTES (Fixed Connectivity) ---
rou_xml = """<?xml version="1.0" encoding="UTF-8"?>
<routes>
    <vType id="car" accel="2.5" decel="4.5" length="5.0" maxSpeed="50" sigma="0.5"/>
    <vType id="taxi" vClass="taxi" accel="3.0" decel="5.0" length="5.0" sigma="0.9" speedFactor="1.2"/>
    <vType id="tourist" vClass="passenger" length="4.5" color="0,255,255" speedFactor="0.6" sigma="0.5"/>
    <vType id="ambulance" vClass="emergency" guiShape="emergency" speedFactor="1.5" sigma="0.0"/>

    <flow id="taxi_flow" type="taxi" begin="0" end="3600" vehsPerHour="80">
        <route edges="grid_in_W grid_to_loop loop_1 loop_exit loop_to_grid grid_out_W"/>
        <stop lane="grid_to_loop_0" duration="20" triggered="false"/> 
    </flow>
    
    <flow id="cruiser_flow" type="tourist" begin="0" end="3600" vehsPerHour="150">
        <route edges="main_in_N_1 main_bridge grid_to_loop loop_1 loop_2 loop_3 loop_4 loop_5 loop_2 loop_3 loop_4 loop_5 loop_exit loop_to_grid grid_out_W"/>
    </flow>

    <flow id="divert_flow" type="car" begin="0" end="3600" vehsPerHour="300" color="255,0,0">
        <route edges="grid_in_W grid_to_loop divert_south"/>
    </flow>
    
    <personFlow id="peds_north" begin="0" end="3600" personsPerHour="80">
        <walk from="main_in_N_1" to="grid_out_W"/>
    </personFlow>
    <personFlow id="peds_south" begin="0" end="3600" personsPerHour="80">
        <walk from="main_in_S" to="grid_to_loop"/>
    </personFlow>
    
    <flow id="main_traffic" type="car" begin="0" end="3600" vehsPerHour="1200">
        <route edges="main_in_N_1 main_bridge main_out_S"/>
    </flow>
    
    <flow id="emergency_run" type="ambulance" begin="100" end="3600" period="400">
        <route edges="main_in_S main_out_N"/>
    </flow>
</routes>
"""

# --- 5. CONFIG ---
sumocfg_xml = """<?xml version="1.0" encoding="UTF-8"?>
<configuration>
    <input>
        <net-file value="chaos.net.xml"/>
        <route-files value="chaos.rou.xml"/>
        <additional-files value="chaos.add.xml"/>
    </input>
    <output>
        <stop-output value="Output/stop_output.xml"/>
    </output>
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
</configuration>
"""

# Write files directly
files = {
    "chaos.nod.xml": nodes_xml,
    "chaos.edg.xml": edges_xml,
    "chaos.add.xml": add_xml,
    "chaos.rou.xml": rou_xml,
    "chaos.sumocfg": sumocfg_xml
}

if not os.path.exists("Output"):
    os.makedirs("Output")

for filename, content in files.items():
    with open(filename, "w", encoding='utf-8') as f:
        f.write(content.strip())
    print(f"✅ Created {filename}")

print("\nAll files generated successfully.")

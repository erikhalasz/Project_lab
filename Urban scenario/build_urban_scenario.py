import os
import subprocess

def run_netconvert():
    print("🛠️  Generating definitions with Pavement & Off-Street Parking...")

    # 1. Define Nodes
    with open("urban.nod.xml", "w") as f:
        f.write("""<nodes>
    <node id="W" x="-200" y="0" />
    <node id="J" x="0"    y="0" /> 
    <node id="E" x="800"  y="0" />
    <node id="N" x="0"    y="100" />
</nodes>""")

    # 2. Define Edges (Roads)
    # CHANGE: We add a 'sidewalk' lane. 
    # Lane 0 = Sidewalk (Pedestrians only)
    # Lane 1 = Bus/Taxi/Bike
    # Lane 2 = Car
    # Lane 3 = Car
    with open("urban.edg.xml", "w") as f:
        f.write("""<edges>
    <edge id="main_in" from="W" to="J" priority="3" numLanes="4" speed="13.89">
        <lane index="0" allow="pedestrian" width="3.0"/>
        <lane index="1" allow="bus taxi bicycle" width="3.5"/>
        <lane index="2" allow="passenger" width="3.2"/>
        <lane index="3" allow="passenger" width="3.2"/>
    </edge>
    
    <edge id="main_out" from="J" to="E" priority="3" numLanes="4" speed="13.89">
        <lane index="0" allow="pedestrian" width="3.0"/>
        <lane index="1" allow="bus taxi bicycle" width="3.5"/>
        <lane index="2" allow="passenger" width="3.2"/>
        <lane index="3" allow="passenger" width="3.2"/>
    </edge>

    <edge id="side_in" from="N" to="J" priority="2" numLanes="1" speed="13.89"/>
    <edge id="side_out" from="J" to="N" priority="2" numLanes="1" speed="13.89"/>
</edges>""")

    # 3. Connections
    with open("urban.con.xml", "w") as f:
        f.write("""<connections>
    <connection from="main_in" to="main_out"/>
    <connection from="side_in" to="main_out"/>
    <connection from="side_in" to="side_out"/>
</connections>""")

    # 4. Detectors & Parking (urban.add.xml)
    # CHANGE: Parking Area is defined ON THE ROADSIDE of Lane 1 (Bus Lane).
    # 'roadSideCapacity' > 0 means cars leave the lane to park.
    # Note: Detectors must now look at Lane 2 (Cars) and Lane 1 (Bus).
    with open("urban.add.xml", "w") as f:
        f.write("""<additional>
    <inductionLoop id="det_side" lane="side_in_0" pos="-10" freq="30" file="urban_detectors.xml"/>
    
    <inductionLoop id="det_main_minus200" lane="main_in_2" pos="5" freq="30" file="urban_detectors.xml"/>
    <inductionLoop id="det_main_plus200" lane="main_out_2" pos="200" freq="30" file="urban_detectors.xml"/>
    <inductionLoop id="det_main_plus400" lane="main_out_2" pos="400" freq="30" file="urban_detectors.xml"/>
    <inductionLoop id="det_main_plus600" lane="main_out_2" pos="600" freq="30" file="urban_detectors.xml"/>

    <parkingArea id="parking_main" lane="main_out_1" startPos="50" endPos="150" roadsideCapacity="10" width="3.0" length="6.0">
    </parkingArea>
</additional>""")

    print("⚙️  Running netconvert...")
    
    cmd = (
        "netconvert "
        "--node-files urban.nod.xml "
        "--edge-files urban.edg.xml "
        "--connection-files urban.con.xml "
        "--output-file urban.net.xml "
        "--tls.set J "
        "--tls.default-type actuated "
        "--crossings.guess "
    )
    
    subprocess.run(cmd, shell=True)
    print("✅ SUCCESS: Network built with Pavements.")

if __name__ == "__main__":
    run_netconvert()
 

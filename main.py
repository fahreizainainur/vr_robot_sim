import pybullet as p
import pybullet_data
import time
import math

# =============================
# SETUP
# =============================

p.connect(p.GUI)
p.setAdditionalSearchPath(pybullet_data.getDataPath())
p.setGravity(0, 0, -9.8)
p.setRealTimeSimulation(0)

p.configureDebugVisualizer(p.COV_ENABLE_MOUSE_PICKING, 0)
p.configureDebugVisualizer(p.COV_ENABLE_GUI, 0)

plane = p.loadURDF("plane.urdf")

# =============================
# RUANGAN PABRIK
# =============================

wall_thickness = 0.2
wall_height = 1.5
room_size = 10

def create_wall(pos, halfExtents):
    col = p.createCollisionShape(p.GEOM_BOX, halfExtents=halfExtents)
    vis = p.createVisualShape(p.GEOM_BOX, halfExtents=halfExtents, rgbaColor=[0.7,0.7,0.7,1])
    p.createMultiBody(0, col, vis, pos)

create_wall([0, room_size/2, wall_height], [room_size/2, wall_thickness, wall_height])
create_wall([0, -room_size/2, wall_height], [room_size/2, wall_thickness, wall_height])
create_wall([room_size/2, 0, wall_height], [wall_thickness, room_size/2, wall_height])
create_wall([-room_size/2, 0, wall_height], [wall_thickness, room_size/2, wall_height])

# obstacle
for i in range(5):
    col = p.createCollisionShape(p.GEOM_BOX, halfExtents=[0.5,0.5,1])
    vis = p.createVisualShape(p.GEOM_BOX, halfExtents=[0.5,0.5,1], rgbaColor=[0.2,0.2,0.8,1])
    p.createMultiBody(0, col, vis, [-3 + i*2, 2, 1])

# =============================
# ROBOT
# =============================

robot = p.loadURDF("r2d2.urdf", [0,0,0.5])

speed = 5
yaw = 0
pitch = -10

print("WASD movement + Mouse look aktif")
print("ESC untuk keluar")

prev_mouse_x = 0
prev_mouse_y = 0
first_mouse = True

camera_mode = "THIRD"   # THIRD / FIRST

camera_distance = 4
camera_yaw = 50
camera_pitch = -25

min_zoom = 1.5
max_zoom = 8

# =============================
# MAIN LOOP
# =============================

while True:

    keys = p.getKeyboardEvents()
    mouse = p.getMouseEvents()

    # =====================
    # MODE SWITCH (V)
    # =====================
    if ord('v') in keys and keys[ord('v')] & p.KEY_WAS_TRIGGERED:
        if camera_mode == "THIRD":
            camera_mode = "FIRST"
        else:
            camera_mode = "THIRD"

    # =====================
    # MOUSE CONTROL
    # =====================

    for m in mouse:

        # Mouse move
        if m[0] == 1:
            dx = m[1]
            dy = m[2]

            camera_yaw -= dx * 0.002
            camera_pitch -= dy * 0.002

            camera_pitch = max(-89, min(-5, camera_pitch))

        # Mouse wheel (zoom)
        if m[0] == 2:
            wheel = m[3]
            camera_distance -= wheel * 0.3
            camera_distance = max(min_zoom, min(max_zoom, camera_distance))
                                
                            

    # =====================
    # WASD FIXED
    # =====================

    vx = 0
    vy = 0

    if ord('w') in keys and keys[ord('w')] & p.KEY_IS_DOWN:
        vx = speed      # maju +X

    if ord('s') in keys and keys[ord('s')] & p.KEY_IS_DOWN:
        vx = -speed     # mundur -X

    if ord('a') in keys and keys[ord('a')] & p.KEY_IS_DOWN:
        vy = speed      # kiri +Y

    if ord('d') in keys and keys[ord('d')] & p.KEY_IS_DOWN:
        vy = -speed     # kanan -Y

    p.resetBaseVelocity(robot, linearVelocity=[vx, vy, 0])


    # =====================
    # THIRD PERSON CAMERA
    # =====================

    pos, _ = p.getBasePositionAndOrientation(robot)

    if camera_mode == "FIRST":

        cam_x = pos[0] + math.cos(camera_yaw) * 0.3
        cam_y = pos[1] + math.sin(camera_yaw) * 0.3
        cam_z = pos[2] + 0.8

        p.resetDebugVisualizerCamera(
            cameraDistance=0.01,
            cameraYaw=math.degrees(camera_yaw),
            cameraPitch=camera_pitch,
            cameraTargetPosition=[cam_x, cam_y, cam_z]
        )

    else:  # THIRD PERSON

        target = [pos[0], pos[1], pos[2] + 0.5]

        # Camera collision check
        ray_from = target
        ray_to = [
            target[0] - math.cos(camera_yaw) * camera_distance,
            target[1] - math.sin(camera_yaw) * camera_distance,
            target[2] + 1
        ]

        ray = p.rayTest(ray_from, ray_to)[0]

        if ray[0] != -1:
            hit_position = ray[3]
            final_distance = math.dist(ray_from, hit_position) - 0.2
        else:
            final_distance = camera_distance

        p.resetDebugVisualizerCamera(
            cameraDistance=final_distance,
            cameraYaw=math.degrees(camera_yaw),
            cameraPitch=camera_pitch,
            cameraTargetPosition=target
        )

    p.stepSimulation()
    time.sleep(1./240.)

p.disconnect()
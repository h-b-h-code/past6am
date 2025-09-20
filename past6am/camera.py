from settings import *

class Camera:
    def __init__(self, engine):
        self.app = engine.app
        self.engine = engine
        #
        self.fake_up = vec3(0.0, 1.0, 0.0)
        #
        self.m_cam: ray.Camera3D = self.get_camera()
        #
        self.target: ray.Vector3 = self.m_cam.target
        self.pos_3d: ray.Vector3 = self.m_cam.position
        self.pos_2d: glm.vec2 = vec2(self.pos_3d.x, self.pos_3d.z)
        #
        self.speed = CAM_SPEED
        self.rot_speed = CAM_ROT_SPEED
        self.cam_step = vec3(0)
        #
        self.forward = vec3(0)
        self.right = vec3(0)
        #
        self.pitch = 0.0
        
        # Store old position for collision detection
        self.old_pos_2d = vec2(self.pos_2d)
        self.old_pos_3d_y = self.pos_3d.y
        
        # Movement state tracking for character controller
        self.movement_input = vec3(0)

    def set_yaw(self):
        delta_yaw = -ray.get_mouse_delta().x * self.rot_speed
        #
        new_target_pos = glm.rotateY(self.forward, delta_yaw)
        self.update_target(new_target_pos)

    def set_pitch(self):
        delta_pitch = -ray.get_mouse_delta().y * self.rot_speed
        self.pitch += delta_pitch
        #
        if -PITCH_LIMIT < self.pitch < PITCH_LIMIT:
            new_target_pos = glm.rotate(self.get_forward(), delta_pitch, self.right)
            self.update_target(new_target_pos)
        else:
            self.pitch = glm.clamp(self.pitch, -PITCH_LIMIT, PITCH_LIMIT)

    def update_target(self, new_target_pos: vec3):
        self.target.x = self.pos_3d.x + new_target_pos.x
        self.target.y = self.pos_3d.y + new_target_pos.y
        self.target.z = self.pos_3d.z + new_target_pos.z

    def pre_update(self):
        # Only store old position if we're actually using collision detection
        if hasattr(self.engine, 'collision_detector') and not getattr(self.engine.collision_detector, 'debug_mode', True):
            self.old_pos_2d = vec2(self.pos_2d)
            self.old_pos_3d_y = self.pos_3d.y
        
        self.init_cam_step()
        self.update_vectors()

    def update(self):
        self.check_cam_step()
        self.update_pos_2d()
        self.set_yaw()
        self.set_pitch()
        
        # Check if character controller exists
        if hasattr(self.engine, 'character_controller'):
            # Use character controller for movement
            self.move_with_character_controller()
        else:
            # Use collision-based movement only if collision detector exists and is enabled
            if hasattr(self.engine, 'collision_detector') and not getattr(self.engine.collision_detector, 'debug_mode', True):
                self.move_with_collision()
            else:
                self.move()  # Use original movement

    def update_vectors(self):
        self.forward = self.get_forward()
        self.right = cross(self.forward, self.fake_up)

    def get_forward(self) -> glm.vec3:
        return normalize(vec3(
            self.target.x - self.pos_3d.x,
            self.target.y - self.pos_3d.y,
            self.target.z - self.pos_3d.z,
        ))

    def init_cam_step(self):
        # Get speed from character controller if available
        if hasattr(self.engine, 'character_controller'):
            self.speed = self.engine.character_controller.get_movement_speed() * self.app.dt
        else:
            self.speed = CAM_SPEED * self.app.dt
            
        self.rot_speed = CAM_ROT_SPEED * self.app.dt
        self.cam_step *= 0
        self.movement_input *= 0

    def step_forward(self):
        movement = self.speed * vec3(self.forward.x, 0, self.forward.z)  # Only horizontal movement
        self.cam_step += movement
        self.movement_input.z += 1

    def step_back(self):
        movement = -self.speed * vec3(self.forward.x, 0, self.forward.z)
        self.cam_step += movement
        self.movement_input.z -= 1

    def step_left(self):
        movement = -self.speed * self.right
        self.cam_step += movement
        self.movement_input.x -= 1

    def step_right(self):
        movement = self.speed * self.right
        self.cam_step += movement
        self.movement_input.x += 1

    def step_up(self):
        # Only allow up movement if no character controller (for backwards compatibility)
        if not hasattr(self.engine, 'character_controller'):
            self.cam_step += self.speed * self.fake_up

    def step_down(self):
        # Only allow down movement if no character controller
        if not hasattr(self.engine, 'character_controller'):
            self.cam_step += -self.speed * self.fake_up

    def jump(self):
        """Handle jump input"""
        if hasattr(self.engine, 'character_controller'):
            self.engine.character_controller.jump()

    def check_cam_step(self):
        dx, dz = self.cam_step.xz
        if dx and dz:
            self.cam_step *= CAM_DIAG_MOVE_CORR

    def move_with_character_controller(self):
        """Move using character controller"""
        dx, dy, dz = self.cam_step
        
        # Store the current target offset before moving
        target_offset = vec3(
            self.target.x - self.pos_3d.x,
            self.target.y - self.pos_3d.y,
            self.target.z - self.pos_3d.z
        )
        
        # Calculate new 2D position (character controller handles Y)
        new_pos_2d = vec2(self.pos_3d.x + dx, self.pos_3d.z + dz)
        
        # Check collision and get adjusted position (only for horizontal movement)
        if hasattr(self.engine, 'collision_detector') and not self.engine.collision_detector.debug_mode:
            adjusted_pos_2d, _ = self.engine.collision_detector.check_collision(
                self.old_pos_2d, new_pos_2d, self.pos_3d.y
            )
        else:
            adjusted_pos_2d = new_pos_2d
        
        # Apply horizontal movement
        self.pos_3d.x = adjusted_pos_2d.x
        self.pos_3d.z = adjusted_pos_2d.y
        
        # Character controller handles Y position through physics
        
        # Restore the target offset to maintain look direction
        self.target.x = self.pos_3d.x + target_offset.x
        self.target.y = self.pos_3d.y + target_offset.y
        self.target.z = self.pos_3d.z + target_offset.z
        
        # Update character controller with movement state
        is_moving = length(vec2(self.movement_input.x, self.movement_input.z)) > 0
        self.engine.character_controller.set_moving(is_moving)

    def move_with_collision(self):
        """Move with collision detection"""
        dx, dy, dz = self.cam_step
        
        # Store the current target offset before moving
        target_offset = vec3(
            self.target.x - self.pos_3d.x,
            self.target.y - self.pos_3d.y,
            self.target.z - self.pos_3d.z
        )
        
        # Calculate new 2D position
        new_pos_2d = vec2(self.pos_3d.x + dx, self.pos_3d.z + dz)
        new_height = self.pos_3d.y + dy
        
        # Check collision and get adjusted position
        collision_detector = self.engine.collision_detector
        adjusted_pos_2d, adjusted_height = collision_detector.check_collision(
            self.old_pos_2d, new_pos_2d, new_height
        )
        
        # Apply the collision-adjusted movement
        self.pos_3d.x = adjusted_pos_2d.x
        self.pos_3d.z = adjusted_pos_2d.y
        self.pos_3d.y = adjusted_height
        
        # Restore the target offset to maintain look direction
        self.target.x = self.pos_3d.x + target_offset.x
        self.target.y = self.pos_3d.y + target_offset.y
        self.target.z = self.pos_3d.z + target_offset.z

    def move(self):
        """Original move method - kept for compatibility but not used when collision is enabled"""
        dx, dy, dz = self.cam_step
        self.move_x(dx)
        self.move_y(dy)
        self.move_z(dz)

    def move_x(self, dx):
        self.pos_3d.x += dx
        self.target.x += dx

    def move_y(self, dy):
        self.pos_3d.y += dy
        self.target.y += dy

    def move_z(self, dz):
        self.pos_3d.z += dz
        self.target.z += dz

    def update_pos_2d(self):
        # 2d position on xz plane
        self.pos_2d[0] = self.pos_3d.x
        self.pos_2d[1] = self.pos_3d.z

    def get_camera(self):
        cam = ray.Camera3D(
            self.engine.level_data.settings['cam_pos'],
            self.engine.level_data.settings['cam_target'],
            self.fake_up.to_tuple(),
            FOV_Y_DEG,
            ray.CAMERA_PERSPECTIVE
        )
        return cam
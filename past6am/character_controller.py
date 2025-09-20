from settings import *
import math

class CharacterController:
    def __init__(self, engine):
        self.engine = engine
        self.camera = engine.camera
        self.collision_detector = engine.collision_detector
        
        # Character physics
        self.gravity = -9.81  # Gravity force
        self.vertical_velocity = 0.0  # Current vertical velocity
        self.jump_force = 4.5  # Jump velocity
        self.max_fall_speed = -15.0  # Terminal velocity
        self.ground_check_distance = 0.1  # Distance to check for ground
        self.step_height = 0.3  # Maximum step height player can climb
        
        # Movement properties
        self.base_speed = CAM_SPEED
        self.sprint_multiplier = 1.8
        self.is_sprinting = False
        self.is_grounded = False
        self.ground_height = 0.0
        
        # Stamina system
        self.max_stamina = 100.0
        self.current_stamina = self.max_stamina
        self.stamina_drain_rate = 25.0  # Per second while sprinting
        self.stamina_recover_rate = 15.0  # Per second while not sprinting
        
        # Head bobbing - reduced for stability
        self.bob_frequency = 1.5  # Slower bobbing
        self.bob_amplitude = 0.02  # Much smaller amplitude to reduce jitter
        self.bob_timer = 0.0
        self.base_camera_height = CAM_HEIGHT
        self.is_moving = False
        
        # Motion blur (simple implementation)
        self.motion_blur_intensity = 0.0
        self.max_blur_intensity = 0.3
        self.blur_decay_rate = 5.0
        
        # Debug timer
        self.debug_timer = 0.0
        
    def update(self, dt):
        """Main update function called every frame"""
        self.update_ground_check()
        self.update_stamina(dt)
        self.update_physics(dt)
        self.update_head_bobbing(dt)
        self.update_motion_blur(dt)
        
        # Simplified debug output (remove after testing)
        self.debug_timer += dt
        if self.debug_timer > 2.0:  # Print debug info every 2 seconds
            print(f"Grounded: {self.is_grounded}, Y-pos: {self.camera.pos_3d.y:.2f}, Ground: {self.ground_height:.2f}")
            self.debug_timer = 0
        
    def update_ground_check(self):
        """Check if character is on ground and get ground height"""
        current_pos_2d = vec2(self.camera.pos_3d.x, self.camera.pos_3d.z)
        
        # Find current sector
        sector_id = self.collision_detector.find_sector_at_position(current_pos_2d)
        if sector_id is not None:
            sector = self.engine.level_data.sectors[sector_id]
            target_ground_height = sector.floor_h
            
            # Smooth ground height transitions to prevent jittering
            if hasattr(self, 'ground_height'):
                height_diff = target_ground_height - self.ground_height
                # Use smaller smoothing for small differences
                if abs(height_diff) < 0.1:
                    self.ground_height = target_ground_height
                else:
                    # Smooth larger transitions
                    self.ground_height += height_diff * 3.0 * self.engine.app.dt
            else:
                self.ground_height = target_ground_height
            
            # More stable ground detection
            camera_bottom = self.camera.pos_3d.y - self.base_camera_height
            distance_to_ground = camera_bottom - self.ground_height
            
            # Only consider grounded if close to ground AND moving downward or stationary
            was_grounded = self.is_grounded
            self.is_grounded = (distance_to_ground <= self.ground_check_distance and 
                              self.vertical_velocity <= 0.1)
            
            # If we just landed, snap to ground to prevent bouncing
            if not was_grounded and self.is_grounded:
                self.camera.pos_3d.y = self.ground_height + self.base_camera_height
                self.vertical_velocity = 0.0
        else:
            self.is_grounded = False
            
    def update_stamina(self, dt):
        """Update stamina based on sprinting state"""
        if self.is_sprinting and self.is_moving and self.current_stamina > 0:
            # Drain stamina while sprinting
            self.current_stamina = max(0, self.current_stamina - self.stamina_drain_rate * dt)
        else:
            # Recover stamina when not sprinting
            self.current_stamina = min(self.max_stamina, 
                                     self.current_stamina + self.stamina_recover_rate * dt)
                                     
    def update_physics(self, dt):
        """Handle gravity and vertical movement"""
        target_ground_y = self.ground_height + self.base_camera_height
        
        if not self.is_grounded:
            # Apply gravity when in air
            self.vertical_velocity += self.gravity * dt
            self.vertical_velocity = max(self.vertical_velocity, self.max_fall_speed)
            
            # Apply vertical movement
            new_y = self.camera.pos_3d.y + self.vertical_velocity * dt
            
            # Check if we should land
            if new_y <= target_ground_y and self.vertical_velocity <= 0:
                # Land on ground
                self.camera.pos_3d.y = target_ground_y
                self.vertical_velocity = 0.0
                self.is_grounded = True
            else:
                # Stay in air
                self.camera.pos_3d.y = new_y
        else:
            # When grounded, stay on ground with smooth adjustments
            current_y = self.camera.pos_3d.y
            height_error = target_ground_y - current_y
            
            # Apply head bobbing
            bob_offset = self.get_head_bob_offset()
            desired_y = target_ground_y + bob_offset
            
            # Smooth correction for height differences
            if abs(height_error) > 0.02:
                # Gradual adjustment to new ground height
                correction_speed = 8.0 if abs(height_error) < 0.2 else 4.0
                self.camera.pos_3d.y += height_error * correction_speed * dt
            else:
                # Direct set when very close
                self.camera.pos_3d.y = desired_y
            
            # Ensure we don't go below ground
            self.camera.pos_3d.y = max(self.camera.pos_3d.y, target_ground_y)
            
            # Reset velocity when grounded
            self.vertical_velocity = 0.0
            
    def update_head_bobbing(self, dt):
        """Update head bobbing when moving"""
        if self.is_moving and self.is_grounded:
            # Update bob timer based on movement speed
            speed_factor = 1.5 if self.is_sprinting else 1.0
            self.bob_timer += self.bob_frequency * speed_factor * dt
        else:
            # Gradually reduce bobbing when not moving
            self.bob_timer *= 0.9
            
    def get_head_bob_offset(self):
        """Calculate head bobbing offset"""
        if not self.is_moving or not self.is_grounded:
            return 0.0
            
        bob_offset = math.sin(self.bob_timer) * self.bob_amplitude
        return bob_offset
        
    def update_motion_blur(self, dt):
        """Update motion blur intensity"""
        # Calculate angular velocity for turning
        mouse_delta = ray.get_mouse_delta()
        angular_speed = abs(mouse_delta.x) + abs(mouse_delta.y)
        
        # Increase blur based on turning speed
        if angular_speed > 5.0:  # Threshold for motion blur
            target_blur = min(self.max_blur_intensity, angular_speed / 50.0)
            self.motion_blur_intensity = target_blur
        else:
            # Decay blur when not turning
            self.motion_blur_intensity = max(0.0, 
                self.motion_blur_intensity - self.blur_decay_rate * dt)
                
    def jump(self):
        """Make character jump"""
        # Only jump if grounded and not already jumping
        if self.is_grounded and abs(self.vertical_velocity) < 0.1:
            self.vertical_velocity = self.jump_force
            self.is_grounded = False
            print(f"Jump! velocity: {self.vertical_velocity}, grounded: {self.is_grounded}")  # Debug
            
    def set_sprinting(self, is_sprinting):
        """Set sprint state"""
        # Can only sprint if we have stamina
        if is_sprinting and self.current_stamina <= 0:
            self.is_sprinting = False
        else:
            self.is_sprinting = is_sprinting
            
    def set_moving(self, is_moving):
        """Set moving state for head bobbing"""
        self.is_moving = is_moving
        
    def get_movement_speed(self):
        """Get current movement speed based on sprint state"""
        if self.is_sprinting and self.current_stamina > 0:
            return self.base_speed * self.sprint_multiplier
        return self.base_speed
        
    def get_stamina_percentage(self):
        """Get stamina as percentage for UI"""
        return self.current_stamina / self.max_stamina
        
    def get_motion_blur_intensity(self):
        """Get motion blur intensity for rendering"""
        return self.motion_blur_intensity
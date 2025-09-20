from settings import *
from data_types import Segment, BSPNode
from utils import is_on_front, cross_2d
import math

class CollisionDetector:
    def __init__(self, engine):
        self.engine = engine
        self.segments = engine.bsp_builder.segments
        self.sectors = engine.level_data.sectors
        self.camera = engine.camera
        
        # Collision parameters
        self.player_radius = 0.3  # Player collision radius
        self.player_height = 1.6  # Player height for ceiling collision
        self.step_height = 0.3    # Maximum step height player can climb
        
        # Debug mode - set to True to disable collision temporarily
        self.debug_mode = True  # Start with collision disabled
        
    def check_collision(self, old_pos_2d: vec2, new_pos_2d: vec2, camera_height: float):
        """
        Check collision for movement from old_pos to new_pos
        Returns adjusted position that avoids collisions
        """
        # Debug mode - disable collision
        if self.debug_mode:
            return new_pos_2d, camera_height
            
        # For now, let's be very permissive - only block if we're very close to solid walls
        adjusted_pos = new_pos_2d
        collision_found = False
        
        # Only check solid walls and only if we're very close
        for segment in self.segments:
            if segment.back_sector_id is None:  # Only solid walls
                if self.circle_line_collision(new_pos_2d, self.player_radius * 0.5, segment):  # Smaller radius
                    collision_found = True
                    break
        
        if collision_found:
            # Try sliding along each axis with very permissive collision
            test_pos = vec2(new_pos_2d.x, old_pos_2d.y)
            if not self.would_collide_with_solid_walls_strict(test_pos):
                adjusted_pos = test_pos
            else:
                test_pos = vec2(old_pos_2d.x, new_pos_2d.y)
                if not self.would_collide_with_solid_walls_strict(test_pos):
                    adjusted_pos = test_pos
                else:
                    adjusted_pos = old_pos_2d
        
        # Get current sector and adjust height
        current_sector_id = self.find_sector_at_position(adjusted_pos)
        adjusted_height = self.check_vertical_collisions(
            adjusted_pos, camera_height, current_sector_id
        )
        
        return adjusted_pos, adjusted_height
    
    def would_collide_with_solid_walls_strict(self, pos: vec2) -> bool:
        """Very strict collision check - only very close to walls"""
        for segment in self.segments:
            if segment.back_sector_id is None:  # Only solid walls
                if self.circle_line_collision(pos, self.player_radius * 0.3, segment):  # Very small radius
                    return True
        return False
    
    def circle_line_collision(self, center: vec2, radius: float, segment: Segment) -> bool:
        """Check collision between circle and line segment"""
        p1, p2 = segment.pos
        
        # Vector from p1 to p2
        line_vec = p2 - p1
        line_length_sq = line_vec.x * line_vec.x + line_vec.y * line_vec.y
        
        if line_length_sq == 0:
            # Line is actually a point
            dist_sq = (center.x - p1.x) ** 2 + (center.y - p1.y) ** 2
            return dist_sq <= radius * radius
        
        # Vector from p1 to center
        to_center = center - p1
        
        # Project center onto line
        t = max(0, min(1, (to_center.x * line_vec.x + to_center.y * line_vec.y) / line_length_sq))
        
        # Find closest point on line segment
        closest_point = p1 + t * line_vec
        
        # Check distance
        dist_sq = (center.x - closest_point.x) ** 2 + (center.y - closest_point.y) ** 2
        return dist_sq <= radius * radius
    
    def check_vertical_collisions(self, pos: vec2, height: float, sector_id: int) -> float:
        """Check and adjust height based on floor and ceiling"""
        if sector_id is None:
            return height
            
        sector = self.sectors[sector_id]
        
        # Floor collision - keep player above floor
        min_height = sector.floor_h + CAM_HEIGHT
        if height < min_height:
            height = min_height
            
        # Ceiling collision - keep player below ceiling
        max_height = sector.ceil_h - (self.player_height - CAM_HEIGHT)
        if height > max_height:
            height = max_height
            
        return height
    
    def find_sector_at_position(self, pos: vec2) -> int:
        """Find which sector contains the given position"""
        # Use a simple approach - find segments close to the position
        candidate_sectors = []
        
        for segment in self.segments:
            # Calculate distance from point to line segment
            dist = self._point_to_segment_distance(pos, segment)
            if dist < 2.0:  # Within reasonable distance
                candidate_sectors.append((dist, segment.sector_id))
                
        # Sort by distance and return closest sector
        if candidate_sectors:
            candidate_sectors.sort(key=lambda x: x[0])
            return candidate_sectors[0][1]
        
        # Fallback to sector 0
        return 0
    
    def _point_to_segment_distance(self, point: vec2, segment: Segment) -> float:
        """Calculate distance from point to line segment"""
        p1, p2 = segment.pos
        
        # Vector from p1 to p2
        line_vec = p2 - p1
        line_length_sq = line_vec.x * line_vec.x + line_vec.y * line_vec.y
        
        if line_length_sq == 0:
            # Line is actually a point
            return math.sqrt((point.x - p1.x) ** 2 + (point.y - p1.y) ** 2)
        
        # Vector from p1 to point
        to_point = point - p1
        
        # Project point onto line
        t = max(0, min(1, (to_point.x * line_vec.x + to_point.y * line_vec.y) / line_length_sq))
        
        # Find closest point on line segment
        closest_point = p1 + t * line_vec
        
        # Return distance
        return math.sqrt((point.x - closest_point.x) ** 2 + (point.y - closest_point.y) ** 2)
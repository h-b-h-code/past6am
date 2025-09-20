from settings import *

class StaminaUI:
    def __init__(self, engine):
        self.engine = engine
        
        # UI positioning and sizing
        self.bar_x = 20
        self.bar_y = WIN_HEIGHT - 80
        self.bar_width = 200
        self.bar_height = 20
        self.border_thickness = 2
        
        # Colors
        self.bg_color = ray.Color(50, 50, 50, 200)
        self.border_color = ray.Color(100, 100, 100, 255)
        self.stamina_full_color = ray.Color(50, 255, 50, 255)
        self.stamina_low_color = ray.Color(255, 50, 50, 255)
        self.stamina_empty_color = ray.Color(100, 100, 100, 255)
        
    def draw(self):
        """Draw the stamina bar on screen"""
        if not hasattr(self.engine, 'character_controller'):
            return
            
        stamina_percentage = self.engine.character_controller.get_stamina_percentage()
        
        # Draw background
        ray.draw_rectangle(
            self.bar_x - self.border_thickness, 
            self.bar_y - self.border_thickness, 
            self.bar_width + 2 * self.border_thickness, 
            self.bar_height + 2 * self.border_thickness, 
            self.border_color
        )
        
        ray.draw_rectangle(
            self.bar_x, self.bar_y, 
            self.bar_width, self.bar_height, 
            self.bg_color
        )
        
        # Draw stamina fill
        if stamina_percentage > 0:
            fill_width = int(self.bar_width * stamina_percentage)
            
            # Color changes based on stamina level
            if stamina_percentage > 0.5:
                fill_color = self.stamina_full_color
            elif stamina_percentage > 0.2:
                # Interpolate between green and red
                t = (stamina_percentage - 0.2) / 0.3
                fill_color = ray.Color(
                    int(255 * (1 - t) + 50 * t),
                    255,
                    50,
                    255
                )
            else:
                fill_color = self.stamina_low_color
                
            ray.draw_rectangle(
                self.bar_x, self.bar_y, 
                fill_width, self.bar_height, 
                fill_color
            )
        
        # Draw stamina text
        stamina_text = f"Stamina: {int(stamina_percentage * 100)}%"
        ray.draw_text(
            stamina_text,
            self.bar_x,
            self.bar_y - 25,
            16,
            ray.WHITE
        )
        
        # Show sprint status
        if self.engine.character_controller.is_sprinting:
            sprint_text = "SPRINTING"
            ray.draw_text(
                sprint_text,
                self.bar_x + self.bar_width - 80,
                self.bar_y - 25,
                16,
                ray.YELLOW
            )
            
    def draw_crosshair(self):
        """Draw a simple crosshair in the center of the screen"""
        center_x = WIN_WIDTH // 2
        center_y = WIN_HEIGHT // 2
        size = 10
        thickness = 2
        
        # Draw crosshair lines
        ray.draw_line(
            center_x - size, center_y,
            center_x + size, center_y,
            ray.WHITE
        )
        ray.draw_line(
            center_x, center_y - size,
            center_x, center_y + size,
            ray.WHITE
        )
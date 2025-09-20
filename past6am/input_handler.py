from settings import *
from enum import IntEnum, auto
from pyray import is_key_down, is_key_pressed, KeyboardKey

class Key(IntEnum):
    FORWARD = KeyboardKey.KEY_W
    BACK = KeyboardKey.KEY_S
    STRAFE_LEFT = KeyboardKey.KEY_A
    STRAFE_RIGHT = KeyboardKey.KEY_D
    UP = KeyboardKey.KEY_Q
    DOWN = KeyboardKey.KEY_E
    MAP = KeyboardKey.KEY_M
    SCREEN_SHOT = KeyboardKey.KEY_O
    DEBUG_COLLISION = KeyboardKey.KEY_C
    JUMP = KeyboardKey.KEY_SPACE
    SPRINT = KeyboardKey.KEY_LEFT_SHIFT

class InputHandler:
    def __init__(self, engine):
        self.engine = engine
        self.camera = engine.camera

    def update(self):
        # Handle sprint input
        is_sprinting = is_key_down(Key.SPRINT)
        if hasattr(self.engine, 'character_controller'):
            self.engine.character_controller.set_sprinting(is_sprinting)
        
        # Handle jump input
        if is_key_pressed(Key.JUMP):
            if hasattr(self.camera, 'jump'):
                self.camera.jump()
        
        # Camera movement controls
        if is_key_down(Key.FORWARD):
            self.camera.step_forward()
        elif is_key_down(Key.BACK):
            self.camera.step_back()

        if is_key_down(Key.STRAFE_RIGHT):
            self.camera.step_right()
        elif is_key_down(Key.STRAFE_LEFT):
            self.camera.step_left()

        # Up/Down movement (only when no character controller)
        if not hasattr(self.engine, 'character_controller'):
            if is_key_down(Key.UP):
                self.camera.step_up()
            elif is_key_down(Key.DOWN):
                self.camera.step_down()

        # Map toggle
        if is_key_pressed(Key.MAP):
            self.engine.map_renderer.should_draw = not self.engine.map_renderer.should_draw
            self.engine.view_renderer.update_screen_tint()

        # Screenshot
        if is_key_pressed(Key.SCREEN_SHOT):
            ray.take_screenshot('screen_shot.png')
            
        # Debug collision toggle
        if is_key_pressed(Key.DEBUG_COLLISION):
            if hasattr(self.engine, 'collision_detector'):
                self.engine.collision_detector.debug_mode = not self.engine.collision_detector.debug_mode
                if self.engine.collision_detector.debug_mode:
                    print("Collision detection DISABLED (debug mode)")
                else:
                    print("Collision detection ENABLED")
            else:
                print("Collision detector not available")
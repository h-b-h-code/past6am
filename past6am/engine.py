from settings import *
from level_data import LevelData
from map_renderer import MapRenderer
from bsp.bsp_builder import BSPTreeBuilder
from bsp.bsp_traverser import BSPTreeTraverser
from camera import Camera
from input_handler import InputHandler
from view_renderer import ViewRenderer
from collision_detector import CollisionDetector
from character_controller import CharacterController  # Add character controller
from stamina_ui import StaminaUI  # Add stamina UI
from time import perf_counter

class Engine:
    def __init__(self, app):
        self.app = app
        #
        self.level_data = LevelData(self)
        self.bsp_builder = BSPTreeBuilder(self)
        #
        self.camera = Camera(self)
        self.input_handler = InputHandler(self)
        #
        self.collision_detector = CollisionDetector(self)
        self.character_controller = CharacterController(self)  # Add character controller
        self.stamina_ui = StaminaUI(self)  # Add UI
        #
        self.bsp_traverser = BSPTreeTraverser(self)
        self.map_renderer = MapRenderer(self)
        self.view_renderer = ViewRenderer(self)

    def update(self):
        self.camera.pre_update()
        #
        self.input_handler.update()
        #
        # Update character controller with delta time
        self.character_controller.update(self.app.dt)
        #
        self.camera.update()
        self.bsp_traverser.update()
        self.view_renderer.update()

    def draw_2d(self):
        if self.map_renderer.should_draw:
            self.map_renderer.draw()
        else:
            ray.draw_fps(10, 10)
            
        # Always draw stamina UI and crosshair
        self.stamina_ui.draw()
        self.stamina_ui.draw_crosshair()

    def draw_3d(self):
        ray.begin_mode_3d(self.camera.m_cam)
        #
        self.view_renderer.draw()
        #
        ray.end_mode_3d()

    def draw(self):
        ray.begin_drawing()
        #
        ray.clear_background(BLACK_COLOR)
        self.draw_3d()
        self.draw_2d()
        #
        ray.end_drawing()
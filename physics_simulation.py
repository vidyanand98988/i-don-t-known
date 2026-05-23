import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import List, Optional, Tuple, Dict
from enum import Enum
from dataclasses import dataclass, field


class PhysicsEffectType(Enum):
    WATER = "water"
    SMOKE = "smoke"
    FIRE = "fire"
    EXPLOSION = "explosion"
    DEBRIS = "debris"
    CLOTH = "cloth"
    HAIR = "hair"
    RAIN = "rain"
    SNOW = "snow"
    BUBBLES = "bubbles"
    DUST = "dust"
    FOG = "fog"
    SPARKS = "sparks"
    MAGIC = "magic"


@dataclass
class Particle:
    position: np.ndarray
    velocity: np.ndarray
    color: np.ndarray
    size: float
    lifetime: float
    age: float = 0.0
    mass: float = 1.0
    temperature: float = 25.0


@dataclass
class PhysicsSimulationConfig:
    effect_type: PhysicsEffectType
    num_particles: int = 1000
    duration: float = 5.0
    gravity: float = 9.81
    wind: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    turbulence: float = 0.1
    emission_rate: int = 100
    particle_lifetime: float = 2.0
    particle_size: float = 0.05
    temperature: float = 25.0
    density: float = 1.0
    viscosity: float = 0.01
    spawn_position: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    spawn_radius: float = 0.5
    initial_velocity: Tuple[float, float, float] = (0.0, 1.0, 0.0)
    velocity_variation: float = 0.3
    color: Tuple[int, int, int] = (255, 255, 255)
    color_variation: Tuple[int, int, int] = (30, 30, 30)


class PhysicsSimulationEngine:
    def __init__(self):
        self.simulations: Dict[str, List[Particle]] = {}
        self.sim_configs = self._init_sim_configs()

    def _init_sim_configs(self) -> Dict[PhysicsEffectType, PhysicsSimulationConfig]:
        return {
            PhysicsEffectType.WATER: PhysicsSimulationConfig(
                effect_type=PhysicsEffectType.WATER,
                num_particles=2000,
                particle_lifetime=3.0,
                gravity=9.81,
                turbulence=0.05,
                density=1000.0,
                viscosity=0.01,
                color=(30, 120, 255),
                color_variation=(20, 40, 30),
                spawn_radius=0.3,
                initial_velocity=(0.0, 2.0, 0.0),
            ),
            PhysicsEffectType.FIRE: PhysicsSimulationConfig(
                effect_type=PhysicsEffectType.FIRE,
                num_particles=1500,
                particle_lifetime=1.5,
                gravity=-0.5,
                turbulence=0.3,
                temperature=800.0,
                density=0.3,
                particle_size=0.08,
                color=(255, 200, 50),
                color_variation=(0, 50, 100),
                spawn_radius=0.4,
                initial_velocity=(0.0, 3.0, 0.0),
                velocity_variation=0.5,
            ),
            PhysicsEffectType.SMOKE: PhysicsSimulationConfig(
                effect_type=PhysicsEffectType.SMOKE,
                num_particles=1000,
                particle_lifetime=4.0,
                gravity=-0.2,
                turbulence=0.4,
                density=0.1,
                particle_size=0.15,
                color=(150, 150, 150),
                color_variation=(50, 50, 50),
                spawn_radius=0.5,
                initial_velocity=(0.0, 1.5, 0.0),
                velocity_variation=0.4,
            ),
            PhysicsEffectType.EXPLOSION: PhysicsSimulationConfig(
                effect_type=PhysicsEffectType.EXPLOSION,
                num_particles=3000,
                particle_lifetime=1.0,
                gravity=2.0,
                turbulence=0.5,
                temperature=1500.0,
                particle_size=0.1,
                color=(255, 100, 20),
                color_variation=(0, 80, 50),
                spawn_radius=0.1,
                initial_velocity=(0.0, 0.0, 0.0),
                velocity_variation=1.0,
            ),
            PhysicsEffectType.RAIN: PhysicsSimulationConfig(
                effect_type=PhysicsEffectType.RAIN,
                num_particles=5000,
                particle_lifetime=2.0,
                gravity=15.0,
                wind=(5.0, 0.0, 0.0),
                turbulence=0.02,
                particle_size=0.02,
                color=(180, 200, 255),
                color_variation=(20, 20, 20),
                spawn_position=(0.0, 10.0, 0.0),
                spawn_radius=5.0,
                initial_velocity=(0.0, -15.0, 0.0),
                velocity_variation=0.1,
            ),
            PhysicsEffectType.SNOW: PhysicsSimulationConfig(
                effect_type=PhysicsEffectType.SNOW,
                num_particles=3000,
                particle_lifetime=5.0,
                gravity=1.0,
                wind=(2.0, 0.0, 1.0),
                turbulence=0.3,
                particle_size=0.03,
                color=(255, 255, 255),
                color_variation=(5, 5, 5),
                spawn_position=(0.0, 8.0, 0.0),
                spawn_radius=4.0,
                initial_velocity=(0.0, -1.0, 0.0),
                velocity_variation=0.2,
            ),
            PhysicsEffectType.SPARKS: PhysicsSimulationConfig(
                effect_type=PhysicsEffectType.SPARKS,
                num_particles=500,
                particle_lifetime=0.8,
                gravity=3.0,
                turbulence=0.1,
                temperature=500.0,
                particle_size=0.02,
                color=(255, 255, 150),
                color_variation=(0, 50, 100),
                spawn_radius=0.1,
                initial_velocity=(0.0, 2.0, 0.0),
                velocity_variation=0.8,
            ),
            PhysicsEffectType.BUBBLES: PhysicsSimulationConfig(
                effect_type=PhysicsEffectType.BUBBLES,
                num_particles=300,
                particle_lifetime=3.0,
                gravity=-0.5,
                turbulence=0.15,
                density=0.01,
                particle_size=0.04,
                color=(200, 230, 255),
                color_variation=(30, 20, 0),
                spawn_radius=0.5,
                initial_velocity=(0.0, 0.5, 0.0),
                velocity_variation=0.3,
            ),
            PhysicsEffectType.DUST: PhysicsSimulationConfig(
                effect_type=PhysicsEffectType.DUST,
                num_particles=500,
                particle_lifetime=6.0,
                gravity=0.1,
                wind=(1.0, 0.0, 0.5),
                turbulence=0.5,
                density=0.05,
                particle_size=0.01,
                color=(200, 180, 150),
                color_variation=(30, 30, 30),
                spawn_radius=3.0,
                initial_velocity=(0.0, 0.2, 0.0),
                velocity_variation=0.5,
            ),
            PhysicsEffectType.FOG: PhysicsSimulationConfig(
                effect_type=PhysicsEffectType.FOG,
                num_particles=2000,
                particle_lifetime=8.0,
                gravity=0.0,
                wind=(0.5, 0.0, 0.3),
                turbulence=0.2,
                density=0.01,
                particle_size=0.3,
                color=(200, 200, 210),
                color_variation=(20, 20, 20),
                spawn_radius=8.0,
                initial_velocity=(0.0, 0.0, 0.0),
                velocity_variation=0.2,
            ),
            PhysicsEffectType.MAGIC: PhysicsSimulationConfig(
                effect_type=PhysicsEffectType.MAGIC,
                num_particles=800,
                particle_lifetime=2.0,
                gravity=-0.3,
                turbulence=0.6,
                temperature=100.0,
                particle_size=0.06,
                color=(180, 100, 255),
                color_variation=(50, 50, 50),
                spawn_radius=0.3,
                initial_velocity=(0.0, 1.0, 0.0),
                velocity_variation=0.7,
            ),
        }

    def simulate(
        self,
        effect_type: PhysicsEffectType,
        num_frames: int,
        config: Optional[PhysicsSimulationConfig] = None,
    ) -> List[Dict]:
        if config is None:
            config = self.sim_configs.get(effect_type, PhysicsSimulationConfig(effect_type=effect_type))

        particles: List[Particle] = []
        frames_data = []
        dt = 0.04

        for frame in range(num_frames):
            new_particles = self._emit_particles(config, int(config.emission_rate * dt))
            particles.extend(new_particles)

            for p in particles:
                self._update_particle(p, dt, config)
            particles = [p for p in particles if p.age < p.lifetime]

            frame_data = self._encode_frame(particles, frame, num_frames)
            frames_data.append(frame_data)

        return frames_data

    def _emit_particles(self, config: PhysicsSimulationConfig, count: int) -> List[Particle]:
        particles = []
        for _ in range(count):
            theta = np.random.uniform(0, 2 * np.pi)
            phi = np.random.uniform(0, np.pi)
            r = np.random.uniform(0, config.spawn_radius)

            pos = np.array([
                config.spawn_position[0] + r * np.sin(phi) * np.cos(theta),
                config.spawn_position[1] + r * np.cos(phi),
                config.spawn_position[2] + r * np.sin(phi) * np.sin(theta),
            ])

            vel_var = config.velocity_variation
            vel = np.array([
                config.initial_velocity[0] + np.random.uniform(-vel_var, vel_var),
                config.initial_velocity[1] + np.random.uniform(-vel_var, vel_var),
                config.initial_velocity[2] + np.random.uniform(-vel_var, vel_var),
            ])

            color = np.array([
                max(0, min(255, config.color[0] + np.random.randint(-config.color_variation[0], config.color_variation[0]))),
                max(0, min(255, config.color[1] + np.random.randint(-config.color_variation[1], config.color_variation[1]))),
                max(0, min(255, config.color[2] + np.random.randint(-config.color_variation[2], config.color_variation[2]))),
            ], dtype=np.float32)

            lifetime = config.particle_lifetime * np.random.uniform(0.7, 1.3)
            size = config.particle_size * np.random.uniform(0.5, 1.5)
            temp = config.temperature * np.random.uniform(0.8, 1.2)

            particles.append(Particle(
                position=pos, velocity=vel, color=color,
                size=size, lifetime=lifetime, temperature=temp,
            ))
        return particles

    def _update_particle(self, p: Particle, dt: float, config: PhysicsSimulationConfig):
        p.age += dt

        gravity_vec = np.array([0.0, -config.gravity, 0.0])
        wind_vec = np.array(config.wind)
        turbulence_vec = np.random.randn(3) * config.turbulence

        acceleration = gravity_vec + wind_vec + turbulence_vec
        if config.effect_type in [PhysicsEffectType.FIRE, PhysicsEffectType.SMOKE]:
            buoyancy = np.array([0.0, config.temperature * 0.001, 0.0])
            acceleration += buoyancy

        p.velocity += acceleration * dt
        drag = 1.0 - config.viscosity * 0.1
        p.velocity *= drag
        p.position += p.velocity * dt

    def _encode_frame(self, particles: List[Particle], frame: int, total_frames: int) -> Dict:
        positions = np.array([p.position for p in particles]) if particles else np.zeros((0, 3))
        velocities = np.array([p.velocity for p in particles]) if particles else np.zeros((0, 3))
        colors = np.array([p.color for p in particles]) if particles else np.zeros((0, 3))
        sizes = np.array([p.size for p in particles]) if particles else np.zeros((0,))
        ages = np.array([p.age / max(p.lifetime, 0.001) for p in particles]) if particles else np.zeros((0,))

        return {
            "frame": frame,
            "num_particles": len(particles),
            "positions": positions.tolist() if len(particles) > 0 else [],
            "velocities": velocities.tolist() if len(particles) > 0 else [],
            "colors": colors.tolist() if len(particles) > 0 else [],
            "sizes": sizes.tolist() if len(particles) > 0 else [],
            "ages": ages.tolist() if len(particles) > 0 else [],
            "progress": (frame + 1) / total_frames,
        }

    def render_particles_to_frames(
        self,
        particle_data: List[Dict],
        width: int = 1920,
        height: int = 1080,
    ) -> List[np.ndarray]:
        frames = []
        for data in particle_data:
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            for i in range(len(data.get("positions", []))):
                pos = data["positions"][i]
                color = data["colors"][i]
                size = data["sizes"][i]
                age = data["ages"][i]

                x = int((pos[0] / 10 + 0.5) * width)
                y = int((pos[1] / 10 + 0.5) * height)
                if 0 <= x < width and 0 <= y < height:
                    alpha = 1.0 - age
                    r, g, b = int(color[0]), int(color[1]), int(color[2])
                    px_size = max(1, int(size * 50))
                    cv2_circle(frame, (x, y), px_size, (b, g, r), -1)

            frames.append(frame)
        return frames

    def get_supported_effects(self) -> List[Dict]:
        return [
            {"id": e.value, "name": e.name.title(), "description": self._get_effect_description(e)}
            for e in PhysicsEffectType
        ]

    def _get_effect_description(self, effect: PhysicsEffectType) -> str:
        descriptions = {
            PhysicsEffectType.WATER: "Realistic water fluid simulation with splashes and waves",
            PhysicsEffectType.SMOKE: "Volumetric smoke simulation with wind advection",
            PhysicsEffectType.FIRE: "Dynamic fire simulation with heat-driven turbulence",
            PhysicsEffectType.EXPLOSION: "High-energy explosion with debris and shockwave",
            PhysicsEffectType.RAIN: "Weather-scale rain particle system with wind",
            PhysicsEffectType.SNOW: "Gentle snowfall with wind drift",
            PhysicsEffectType.BUBBLES: "Buoyant bubble simulation for underwater scenes",
            PhysicsEffectType.DUST: "Fine dust particles for atmospheric depth",
            PhysicsEffectType.FOG: "Volumetric fog for atmospheric mood",
            PhysicsEffectType.SPARKS: "High-temperature sparks for welding/impact effects",
            PhysicsEffectType.MAGIC: "Magical particle effects with floating glow",
            PhysicsEffectType.DEBRIS: "Flying debris for destruction scenes",
            PhysicsEffectType.CLOTH: "Cloth simulation for fabric movement",
            PhysicsEffectType.HAIR: "Hair strand physics simulation",
        }
        return descriptions.get(effect, "Particle physics effect")


def cv2_circle(img, center, radius, color, thickness):
    h, w = img.shape[:2]
    cx, cy = center
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy <= radius * radius:
                x, y = cx + dx, cy + dy
                if 0 <= x < w and 0 <= y < h:
                    img[y, x] = color


class FluidSimulator:
    def __init__(self, width: int = 256, height: int = 256):
        self.width = width
        self.height = height
        self.u = np.zeros((height, width), dtype=np.float32)
        self.v = np.zeros((height, width), dtype=np.float32)
        self.density = np.zeros((height, width), dtype=np.float32)
        self.temperature = np.ones((height, width), dtype=np.float32) * 20.0

    def simulate_step(self, dt: float = 0.1, smoke_source: Optional[Tuple[int, int]] = None):
        if smoke_source:
            self.density[smoke_source[1], smoke_source[0]] += 1.0
            self.temperature[smoke_source[1], smoke_source[0]] = 100.0

        for _ in range(3):
            self._advect_velocity(dt)
            self._add_buoyancy()
            self._project()

        self._advect_density(dt)
        self._dissipate(0.99)

    def _advect_velocity(self, dt: float):
        h, w = self.height, self.width
        new_u = np.zeros_like(self.u)
        new_v = np.zeros_like(self.v)

        for j in range(1, h - 1):
            for i in range(1, w - 1):
                x = i - dt * w * self.u[j, i]
                y = j - dt * h * self.v[j, i]
                x = max(0.5, min(w - 1.5, x))
                y = max(0.5, min(h - 1.5, y))
                i0, i1 = int(x), int(x) + 1
                j0, j1 = int(y), int(y) + 1
                sx, sy = x - i0, y - j0
                new_u[j, i] = (1 - sy) * ((1 - sx) * self.u[j0, i0] + sx * self.u[j0, i1]) + sy * ((1 - sx) * self.u[j1, i0] + sx * self.u[j1, i1])
                new_v[j, i] = (1 - sy) * ((1 - sx) * self.v[j0, i0] + sx * self.v[j0, i1]) + sy * ((1 - sx) * self.v[j1, i0] + sx * self.v[j1, i1])

        self.u, self.v = new_u, new_v

    def _add_buoyancy(self):
        ambient_temp = 20.0
        alpha = 0.1
        beta = 0.01
        self.v += alpha * (self.temperature - ambient_temp) - beta * self.density

    def _project(self):
        h, w = self.height, self.width
        div = np.zeros((h, w))
        p = np.zeros((h, w))

        for j in range(1, h - 1):
            for i in range(1, w - 1):
                div[j, i] = -0.5 * (self.u[j, i+1] - self.u[j, i-1] + self.v[j+1, i] - self.v[j-1, i])

        for _ in range(20):
            for j in range(1, h - 1):
                for i in range(1, w - 1):
                    p[j, i] = (div[j, i] + p[j-1, i] + p[j+1, i] + p[j, i-1] + p[j, i+1]) / 4.0

            p[0, :] = p[1, :]
            p[-1, :] = p[-2, :]
            p[:, 0] = p[:, 1]
            p[:, -1] = p[:, -2]

        for j in range(1, h - 1):
            for i in range(1, w - 1):
                self.u[j, i] -= 0.5 * (p[j, i+1] - p[j, i-1])
                self.v[j, i] -= 0.5 * (p[j+1, i] - p[j-1, i])

    def _advect_density(self, dt: float):
        h, w = self.height, self.width
        new_density = np.zeros_like(self.density)
        for j in range(1, h - 1):
            for i in range(1, w - 1):
                x = i - dt * w * self.u[j, i]
                y = j - dt * h * self.v[j, i]
                x = max(0.5, min(w - 1.5, x))
                y = max(0.5, min(h - 1.5, y))
                i0, i1 = int(x), int(x) + 1
                j0, j1 = int(y), int(y) + 1
                sx, sy = x - i0, y - j0
                new_density[j, i] = (1 - sy) * ((1 - sx) * self.density[j0, i0] + sx * self.density[j0, i1]) + sy * ((1 - sx) * self.density[j1, i0] + sx * self.density[j1, i1])
        self.density = new_density

    def _dissipate(self, factor: float):
        self.density *= factor
        self.temperature = 20.0 + (self.temperature - 20.0) * factor

    def get_density_map(self) -> np.ndarray:
        return self.density

    def render_frame(self) -> np.ndarray:
        normalized = np.clip(self.density / np.max(self.density + 1e-8), 0, 1)
        return (normalized * 255).astype(np.uint8)

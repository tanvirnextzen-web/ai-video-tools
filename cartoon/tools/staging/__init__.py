"""Staging as data: sets (assets-library/sets/*.set.json), the cast's sizes (cast.json), marks, and
shots planned from where everyone stands. See README.md.

    from staging import build
    scene, info = build(json.load(open("ep.staging.json")), "ep.scene.json")
"""
from .build import build, place, shadow_art
from .camera import auto_shots, plan
from .episode import build_episode
from .sets import list_sets, load_cast, load_set

__all__ = ["build", "place", "shadow_art", "auto_shots", "plan", "list_sets", "load_cast", "load_set",
           "build_episode"]

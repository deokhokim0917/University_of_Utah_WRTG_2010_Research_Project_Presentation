"""GROUNDED v5.1 // An AI Verification Desk -- a game by Deokho Kim
WRTG 2010-306 research presentation game (Dr. Segal, Fall 2026), University of Utah ECE.

Run locally:   pip install pygame-ce   then   python main.py
Web build:     pip install pygbag      then   pygbag .   (from the repo root)
"""
import asyncio

import pygame  # noqa: F401  (imported here so the pygbag web build knows to load pygame-ce)

from src.game import main

if __name__ == "__main__":
    asyncio.run(main())

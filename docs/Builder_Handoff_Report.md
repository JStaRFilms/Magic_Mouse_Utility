# OpenMagic Enhancer (Minimal Edition)

## Status: Ready

Single-feature build for maximum stability.

## Feature

| Gesture | Trigger | Action |
|---------|---------|--------|
| **Desktop Switch** | Power swipe (50+ accumulated scroll ticks) | `Win+Ctrl+Arrow` |

*All other features removed to avoid conflicts with native Bootcamp scrolling.*

## Usage

```bash
python main.py
```

## Tuning (`src/interceptor.py`)

| Parameter | Default | Description |
|-----------|---------|-------------|
| `SWIPE_THRESHOLD` | 50 | Accumulation required to trigger |
| `RESET_TIMEOUT` | 0.2s | Idle time before accumulator resets |
| `COOLDOWN` | 1.0s | Delay before next switch allowed |

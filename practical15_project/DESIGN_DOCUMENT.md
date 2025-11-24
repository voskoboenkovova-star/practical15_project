# DESIGN DOCUMENT — Practical 15: Persistence

## Goal
Implement reliable persistence (save/load) for the text game so a user can continue from the last saved state.

## Chosen approach
Use JSON serialization to persist `GameState` into files located in the `data/` folder. JSON is human-readable, simple, and adequate for the game's data model.

## What is saved
- participants: their profiles and current HP
- tick (current round)
- history: list of TurnRecords
- engine metadata (optional)

## Resume behavior
On `resume` CLI command the system tries to load `data/last_save.json`. If present, restores the GameEngine state so the user can continue.

## Notes
- Designed to be robust: load functions validate presence of fields.
- Easy to extend: add buffs, inventories, or world state to GameState for saving.

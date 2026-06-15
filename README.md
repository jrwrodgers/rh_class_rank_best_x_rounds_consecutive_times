# Class Rank: Best X Rounds (Consecutive Times)

A [RotorHazard](https://github.com/RotorHazard/RotorHazard) plugin that adds a class ranking method based on each pilot's best round(s), scored by consecutive lap time.

For every pilot in a class, the plugin selects their fastest rounds (by consecutive-lap performance), sums those times, and produces a class leaderboard. This is useful for events where overall class standing should reflect a pilot's best heats rather than a single run or cumulative total across every round.

## Features

- Ranks pilots using their **best X rounds** in a class (configurable per class, default **3**)
- Scoring is based on **consecutive lap time** (uses RotorHazard's global *Fastest N Consecutive Laps* setting)
- Leaderboard columns: **Laps**, **Rounds / Time**, **Starts**, and a breakdown of which rounds were counted
- Supports standard and grouped round types

## Requirements

- [RotorHazard](https://github.com/RotorHazard/RotorHazard) with RHAPI version **1.0** or newer
- Races in the class must have results available (the plugin reads `by_consecutives` data from completed races)

## Installation

### Option 1: Community Plugins (recommended)

If this plugin is published to the RotorHazard Community Plugins catalog:

1. Open **Settings → Plugins → Community Plugins**
2. Find **Class Rank: Best X Rounds Consecutive Times** and install it
3. Restart the RotorHazard server if prompted

### Option 2: Manual install

1. Copy the plugin folder to your RotorHazard data directory:

   ```
   custom_plugins/rh_class_rank_best_x_round_consecutive_times/
   ```

   → `~/rh-data/plugins/rh_class_rank_best_x_round_consecutive_times/`

   On a typical Raspberry Pi install, `~/rh-data` is the data directory. See the [RotorHazard Plugins documentation](https://github.com/RotorHazard/RotorHazard/blob/main/doc/Plugins.md#installing-and-running-manually) for details on your setup.

2. Restart the RotorHazard server.

3. Check the server log on startup — you should see the plugin load without import errors.

## Usage

1. Create or edit a **Class** in RotorHazard.
2. Set **Ranking** to **Laps/Time: Best X Rounds (Consecutive)**.
3. Configure **Number of rounds** (how many of each pilot's best rounds to include; default is 3).
4. Run races in the class as usual. After results are recorded, the **Class Ranking** panel shows the computed leaderboard.

The consecutive lap count (e.g. best 3 consecutive laps) comes from the global RotorHazard setting **Consecutives Count** (`consecutivesCount` in server options), not from this plugin.

## How ranking works

### Selecting each pilot's best rounds

For each pilot, all round results in the class are considered. Rounds are ordered by:

1. **Consecutive lap base** (higher is better — more laps in the consecutive set)
2. **Consecutive lap time** (lower is better)
3. **Lap count** (higher is better)
4. **Total race time** (lower is better)

The top **X** rounds from that ordering are kept for that pilot.

### Class leaderboard order

Pilots are ranked by:

1. **Number of counted rounds** (pilots with fewer than X completed rounds rank lower)
2. **Sum of consecutive times** across counted rounds (lower is better)
3. **Total laps** across counted rounds (higher is better)

Ties on rounds count, total consecutive time, and laps share the same position.

## Configuration

| Setting | Where | Default | Description |
|--------|--------|---------|-------------|
| Number of rounds | Class ranking settings | `3` | How many best rounds per pilot to include |
| Consecutives count | RotorHazard server options | `3` | How many consecutive laps define each round's score |

## Plugin details

| | |
|--|--|
| **Registered name** | `Laps/Time: Best X Rounds (Consecutive)` |
| **Version** | 1.0.0 |
| **Author** | [JRo](https://github.com/jrwrodgers) |

## License

This project is licensed under the [MIT License](LICENSE).

## Links

- [RotorHazard](https://github.com/RotorHazard/RotorHazard)
- [RotorHazard Plugins documentation](https://github.com/RotorHazard/RotorHazard/blob/main/doc/Plugins.md)
- [Class Ranking plugin API](https://github.com/RotorHazard/RotorHazard/blob/main/doc/Plugins.md#class-ranking)

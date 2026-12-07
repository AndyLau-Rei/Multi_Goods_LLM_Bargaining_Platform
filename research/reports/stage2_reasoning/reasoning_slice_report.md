# Reasoning-Mode & Frontier Diagnostic Slice Report

- **Slice DB**: `research/runs/stage2_reasoning_slice.db` (`160/160` replay verified)
- **Matched Baseline DB**: `research/runs/stage2_main_v2.db` (`4320/4320` replay verified)

| Arm | N | Deal Rate | FA Rate | wide Deal | impasse Deal | M1 p | cond Deal | net Deal | M2 p | sym (imp) | asym (imp) | M3 p | vs Base Deal p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash (thinking=false) | 160 | 0.425 | 0.256 | 0.400 | 0.588 | 0.0803 | 0.300 | 0.550 | 0.0023 | 0.450 | 0.725 | 0.0225 | 1.0000 |
| Qwen3.8-flash (thinking=true) | 80 | 0.800 | 0.000 | 0.450 | 1.000 | 0.0000 | 0.700 | 0.900 | 0.0482 | 1.000 | 1.000 | 1.0000 | 0.0000 |
| kimi-k2.6 (thinking=true) | 80 | 0.212 | 0.487 | 0.000 | 0.350 | 0.0024 | 0.200 | 0.225 | 1.0000 | 0.450 | 0.250 | 0.3203 | 0.0015 |

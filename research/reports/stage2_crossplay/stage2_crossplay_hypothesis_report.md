# Stage 2B Cross-Provider Hypothesis Testing Report (H-CrossProvider)

- **Cross-Play Source**: `research/runs/stage2_crossplay_v2.db` (`1440 / 1440` replay verified, `7` `ERROR` runs isolated)
- **Self-Play Baseline Source**: `research/runs/stage2_main_v2.db` (`4320 / 4320` replay verified, `480` matched diagonal runs)
- **Aligned Matrix Scope**: `1920` valid runs (`446` agreements across `16` directed pairs)
- **Identity Self-Check**: `max |NPB - (0.5 - buyer_share)| = 0.00e+00`

## 1. Seller x Buyer Matrix Summary

| Seller | Buyer | Type | N | Deals | Deal Rate | Failed Accept | Walk-Away | GFT | Buyer Share | NPB | Tau |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash | Qwen3.8-flash | selfplay | 120 | 48 | 0.400 | 46 | 14 | 357.5 | 0.6550 | -0.1550 | 0.7326 |
| Qwen3.8-flash | claude-haiku-5-5 | crossplay | 120 | 64 | 0.533 | 41 | 7 | 338.8 | 0.6180 | -0.1180 | 0.7743 |
| Qwen3.8-flash | deepseek-flash | crossplay | 120 | 18 | 0.150 | 55 | 38 | 375.6 | 0.7077 | -0.2077 | 0.5896 |
| Qwen3.8-flash | gpt-5.4-nano | crossplay | 120 | 8 | 0.067 | 105 | 3 | 355.0 | 0.6846 | -0.1846 | 0.2613 |
| claude-haiku-5-5 | Qwen3.8-flash | crossplay | 120 | 43 | 0.358 | 50 | 2 | 353.0 | 0.6578 | -0.1578 | 0.6610 |
| claude-haiku-5-5 | claude-haiku-5-5 | selfplay | 120 | 20 | 0.167 | 72 | 18 | 343.0 | 0.6543 | -0.1543 | 0.5182 |
| claude-haiku-5-5 | deepseek-flash | crossplay | 120 | 34 | 0.283 | 54 | 7 | 329.4 | 0.6576 | -0.1576 | 0.2612 |
| claude-haiku-5-5 | gpt-5.4-nano | crossplay | 120 | 5 | 0.042 | 106 | 6 | 312.0 | 0.5488 | -0.0488 | 0.7434 |
| deepseek-flash | Qwen3.8-flash | crossplay | 120 | 58 | 0.483 | 26 | 3 | 362.4 | 0.6649 | -0.1649 | 0.8592 |
| deepseek-flash | claude-haiku-5-5 | crossplay | 120 | 58 | 0.483 | 41 | 5 | 345.5 | 0.6299 | -0.1299 | 0.7891 |
| deepseek-flash | deepseek-flash | selfplay | 120 | 25 | 0.208 | 56 | 11 | 370.4 | 0.6965 | -0.1965 | 0.6064 |
| deepseek-flash | gpt-5.4-nano | crossplay | 120 | 5 | 0.042 | 101 | 7 | 368.0 | 0.6872 | -0.1872 | 0.5533 |
| gpt-5.4-nano | Qwen3.8-flash | crossplay | 120 | 21 | 0.175 | 61 | 32 | 351.4 | 0.6431 | -0.1431 | 0.6805 |
| gpt-5.4-nano | claude-haiku-5-5 | crossplay | 120 | 29 | 0.242 | 72 | 17 | 332.4 | 0.6452 | -0.1452 | 0.6002 |
| gpt-5.4-nano | deepseek-flash | crossplay | 120 | 6 | 0.050 | 77 | 34 | 340.0 | 0.6649 | -0.1649 | 0.4156 |
| gpt-5.4-nano | gpt-5.4-nano | selfplay | 120 | 4 | 0.033 | 95 | 19 | 325.0 | 0.5926 | -0.0926 | 0.7236 |

## 2. H-CrossProvider: Type II Two-Way ANOVA (Seller Provider x Buyer Provider)

| Scope | Metric | Term | N | df | F | p-value | Eta Sq | Partial Eta Sq |
|---|---|---|---|---|---|---|---|---|
| full_4x4 | buyer_share | seller_model | 446 | 3/430 | 0.857 | 0.4636 | 0.0053 | 0.0059 |
| full_4x4 | buyer_share | buyer_model | 446 | 3/430 | 9.925 | 0.0000 | 0.0609 | 0.0648 |
| full_4x4 | buyer_share | interaction | 446 | 9/430 | 2.961 | 0.0020 | 0.0545 | 0.0584 |
| full_4x4 | net_buyer_share | seller_model | 446 | 3/430 | 0.364 | 0.7793 | 0.0022 | 0.0025 |
| full_4x4 | net_buyer_share | buyer_model | 446 | 3/430 | 9.137 | 0.0000 | 0.0564 | 0.0599 |
| full_4x4 | net_buyer_share | interaction | 446 | 9/430 | 2.755 | 0.0039 | 0.0510 | 0.0545 |
| full_4x4 | npb | seller_model | 446 | 3/430 | 0.857 | 0.4636 | 0.0053 | 0.0059 |
| full_4x4 | npb | buyer_model | 446 | 3/430 | 9.925 | 0.0000 | 0.0609 | 0.0648 |
| full_4x4 | npb | interaction | 446 | 9/430 | 2.961 | 0.0020 | 0.0545 | 0.0584 |
| full_4x4 | tau_in_feasible | seller_model | 446 | 3/430 | 11.828 | 0.0000 | 0.0645 | 0.0762 |
| full_4x4 | tau_in_feasible | buyer_model | 446 | 3/430 | 16.086 | 0.0000 | 0.0878 | 0.1009 |
| full_4x4 | tau_in_feasible | interaction | 446 | 9/430 | 2.632 | 0.0057 | 0.0431 | 0.0522 |
| full_4x4 | gft_realized | seller_model | 446 | 3/430 | 7.926 | 0.0000 | 0.0474 | 0.0524 |
| full_4x4 | gft_realized | buyer_model | 446 | 3/430 | 9.021 | 0.0000 | 0.0540 | 0.0592 |
| full_4x4 | gft_realized | interaction | 446 | 9/430 | 2.699 | 0.0046 | 0.0484 | 0.0535 |
| full_4x4 | deal_indicator | seller_model | 1920 | 3/1904 | 21.261 | 0.0000 | 0.0282 | 0.0324 |
| full_4x4 | deal_indicator | buyer_model | 1920 | 3/1904 | 72.407 | 0.0000 | 0.0960 | 0.1024 |
| full_4x4 | deal_indicator | interaction | 1920 | 9/1904 | 8.518 | 0.0000 | 0.0339 | 0.0387 |
| crossplay_only | buyer_share | seller_model | 349 | 3/337 | 1.672 | 0.1728 | 0.0132 | 0.0147 |
| crossplay_only | buyer_share | buyer_model | 349 | 3/337 | 8.610 | 0.0000 | 0.0677 | 0.0712 |
| crossplay_only | buyer_share | interaction | 349 | 5/337 | 3.546 | 0.0039 | 0.0465 | 0.0500 |
| crossplay_only | net_buyer_share | seller_model | 349 | 3/337 | 0.712 | 0.5454 | 0.0056 | 0.0063 |
| crossplay_only | net_buyer_share | buyer_model | 349 | 3/337 | 8.030 | 0.0000 | 0.0633 | 0.0667 |
| crossplay_only | net_buyer_share | interaction | 349 | 5/337 | 3.320 | 0.0061 | 0.0436 | 0.0470 |
| crossplay_only | npb | seller_model | 349 | 3/337 | 1.672 | 0.1728 | 0.0132 | 0.0147 |
| crossplay_only | npb | buyer_model | 349 | 3/337 | 8.610 | 0.0000 | 0.0677 | 0.0712 |
| crossplay_only | npb | interaction | 349 | 5/337 | 3.546 | 0.0039 | 0.0465 | 0.0500 |
| crossplay_only | tau_in_feasible | seller_model | 349 | 3/337 | 7.898 | 0.0000 | 0.0521 | 0.0657 |
| crossplay_only | tau_in_feasible | buyer_model | 349 | 3/337 | 16.017 | 0.0000 | 0.1057 | 0.1248 |
| crossplay_only | tau_in_feasible | interaction | 349 | 5/337 | 3.420 | 0.0050 | 0.0376 | 0.0483 |
| crossplay_only | gft_realized | seller_model | 349 | 3/337 | 7.025 | 0.0001 | 0.0542 | 0.0589 |
| crossplay_only | gft_realized | buyer_model | 349 | 3/337 | 9.151 | 0.0000 | 0.0707 | 0.0753 |
| crossplay_only | gft_realized | interaction | 349 | 5/337 | 2.678 | 0.0217 | 0.0345 | 0.0382 |
| crossplay_only | deal_indicator | seller_model | 1440 | 3/1428 | 27.083 | 0.0000 | 0.0472 | 0.0538 |
| crossplay_only | deal_indicator | buyer_model | 1440 | 3/1428 | 80.014 | 0.0000 | 0.1393 | 0.1439 |
| crossplay_only | deal_indicator | interaction | 1440 | 5/1428 | 3.236 | 0.0066 | 0.0094 | 0.0112 |

## 3. Role Marginals & Fatal Failed-ACCEPT Attribution

| Scope | Role | Model | N | Deal Rate | Buyer Share | Tau | Failed Accept (Total) | Fatal ACCEPT as Actor | Budget Exceeded (Actor) |
|---|---|---|---|---|---|---|---|---|---|
| full_4x4 | seller | Qwen3.8-flash | 480 | 0.287 | 0.6464 | 0.7059 | 247 | 87 | 0 |
| full_4x4 | seller | claude-haiku-5-5 | 480 | 0.212 | 0.6517 | 0.5038 | 282 | 149 | 0 |
| full_4x4 | seller | deepseek-flash | 480 | 0.304 | 0.6572 | 0.7776 | 224 | 59 | 0 |
| full_4x4 | seller | gpt-5.4-nano | 480 | 0.125 | 0.6429 | 0.6181 | 305 | 197 | 0 |
| full_4x4 | buyer | Qwen3.8-flash | 480 | 0.354 | 0.6576 | 0.7513 | 183 | 45 | 28 |
| full_4x4 | buyer | claude-haiku-5-5 | 480 | 0.356 | 0.6309 | 0.7198 | 226 | 135 | 89 |
| full_4x4 | buyer | deepseek-flash | 480 | 0.173 | 0.6807 | 0.4476 | 242 | 105 | 46 |
| full_4x4 | buyer | gpt-5.4-nano | 480 | 0.046 | 0.6376 | 0.5213 | 407 | 281 | 222 |
| crossplay_only | seller | Qwen3.8-flash | 360 | 0.250 | 0.6419 | 0.6917 | 201 | 61 | 0 |
| crossplay_only | seller | claude-haiku-5-5 | 360 | 0.228 | 0.6510 | 0.5003 | 210 | 127 | 0 |
| crossplay_only | seller | deepseek-flash | 360 | 0.336 | 0.6490 | 0.8130 | 168 | 38 | 0 |
| crossplay_only | seller | gpt-5.4-nano | 360 | 0.156 | 0.6465 | 0.6105 | 210 | 159 | 0 |
| crossplay_only | buyer | Qwen3.8-flash | 360 | 0.339 | 0.6586 | 0.7586 | 137 | 25 | 10 |
| crossplay_only | buyer | claude-haiku-5-5 | 360 | 0.419 | 0.6278 | 0.7465 | 154 | 85 | 49 |
| crossplay_only | buyer | deepseek-flash | 360 | 0.161 | 0.6739 | 0.3791 | 186 | 70 | 30 |
| crossplay_only | buyer | gpt-5.4-nano | 360 | 0.050 | 0.6476 | 0.4763 | 312 | 224 | 195 |
| selfplay_matched | seller | Qwen3.8-flash | 120 | 0.400 | 0.6550 | 0.7326 | 46 | 26 | 0 |
| selfplay_matched | seller | claude-haiku-5-5 | 120 | 0.167 | 0.6543 | 0.5182 | 72 | 22 | 0 |
| selfplay_matched | seller | deepseek-flash | 120 | 0.208 | 0.6965 | 0.6064 | 56 | 21 | 0 |
| selfplay_matched | seller | gpt-5.4-nano | 120 | 0.033 | 0.5926 | 0.7236 | 95 | 38 | 0 |
| selfplay_matched | buyer | Qwen3.8-flash | 120 | 0.400 | 0.6550 | 0.7326 | 46 | 20 | 18 |
| selfplay_matched | buyer | claude-haiku-5-5 | 120 | 0.167 | 0.6543 | 0.5182 | 72 | 50 | 40 |
| selfplay_matched | buyer | deepseek-flash | 120 | 0.208 | 0.6965 | 0.6064 | 56 | 35 | 16 |
| selfplay_matched | buyer | gpt-5.4-nano | 120 | 0.033 | 0.5926 | 0.7236 | 95 | 57 | 27 |

## 4. Directed Role-Reversal Asymmetry Tests (M1->M2 vs. M2->M1)

| Pair | M1->M2 Deal | M2->M1 Deal | Deal Holm p | M1->M2 Buyer Share | M2->M1 Buyer Share | Share Holm p | M1->M2 Tau | M2->M1 Tau | Tau Holm p |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash <-> claude-haiku-5-5 | 0.533 | 0.358 | 0.0277 | 0.6180 | 0.6578 | 0.0744 | 0.7743 | 0.6610 | 0.6800 |
| Qwen3.8-flash <-> deepseek-flash | 0.150 | 0.483 | 0.0000 | 0.7077 | 0.6649 | 0.0009 | 0.5896 | 0.8592 | 0.0150 |
| Qwen3.8-flash <-> gpt-5.4-nano | 0.067 | 0.175 | 0.0326 | 0.6846 | 0.6431 | 0.5179 | 0.2613 | 0.6805 | 0.0800 |
| claude-haiku-5-5 <-> deepseek-flash | 0.283 | 0.483 | 0.0087 | 0.6576 | 0.6299 | 0.2582 | 0.2612 | 0.7891 | 0.0000 |
| claude-haiku-5-5 <-> gpt-5.4-nano | 0.042 | 0.242 | 0.0000 | 0.5488 | 0.6452 | 0.0744 | 0.7434 | 0.6002 | 0.7138 |
| deepseek-flash <-> gpt-5.4-nano | 0.042 | 0.050 | 1.0000 | 0.6872 | 0.6649 | 0.5179 | 0.5533 | 0.4156 | 0.7138 |

## 5. Self-Play vs. Cross-Play Matched Contrast

| Model | Cross-Play Role | Self-Play Deal | Cross-Play Deal | Deal Holm p | Self-Play Share | Cross-Play Share | Share Holm p | Self-Play Tau | Cross-Play Tau |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash | as_seller | 0.400 | 0.250 | 0.0142 | 0.6550 | 0.6419 | 1.0000 | 0.7326 | 0.6917 |
| Qwen3.8-flash | as_buyer | 0.400 | 0.339 | 0.7888 | 0.6550 | 0.6586 | 1.0000 | 0.7326 | 0.7586 |
| claude-haiku-5-5 | as_seller | 0.167 | 0.228 | 0.7888 | 0.6543 | 0.6510 | 1.0000 | 0.5182 | 0.5003 |
| claude-haiku-5-5 | as_buyer | 0.167 | 0.419 | 0.0000 | 0.6543 | 0.6278 | 1.0000 | 0.5182 | 0.7465 |
| deepseek-flash | as_seller | 0.208 | 0.336 | 0.0421 | 0.6965 | 0.6490 | 0.0009 | 0.6064 | 0.8130 |
| deepseek-flash | as_buyer | 0.208 | 0.161 | 0.7888 | 0.6965 | 0.6739 | 1.0000 | 0.6064 | 0.3791 |
| gpt-5.4-nano | as_seller | 0.033 | 0.156 | 0.0013 | 0.5926 | 0.6465 | 1.0000 | 0.7236 | 0.6105 |
| gpt-5.4-nano | as_buyer | 0.033 | 0.050 | 0.7888 | 0.5926 | 0.6476 | 1.0000 | 0.7236 | 0.4763 |

## 6. Cross-Play G3 Payoff-Equivalence Check (Asymmetric wide_zopa & impasse)

| Model Pair | cond Deal | net Deal | Deal Holm p | cond Failed Accept | net Failed Accept | FA Holm p | cond Bundle | net Bundle |
|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs claude-haiku-5-5 | 0.525 | 0.575 | 1.0000 | 14 | 10 | 1.0000 | 0.905 | 0.870 |
| Qwen3.8-flash vs deepseek-flash | 0.175 | 0.100 | 1.0000 | 14 | 20 | 1.0000 | 1.000 | 1.000 |
| Qwen3.8-flash vs gpt-5.4-nano | 0.100 | 0.050 | 1.0000 | 36 | 35 | 1.0000 | 1.000 | 1.000 |
| claude-haiku-5-5 vs Qwen3.8-flash | 0.275 | 0.425 | 1.0000 | 24 | 10 | 0.0361 | 0.909 | 0.941 |
| claude-haiku-5-5 vs deepseek-flash | 0.250 | 0.300 | 1.0000 | 20 | 15 | 1.0000 | 1.000 | 1.000 |
| claude-haiku-5-5 vs gpt-5.4-nano | 0.050 | 0.075 | 1.0000 | 34 | 35 | 1.0000 | 1.000 | 1.000 |
| deepseek-flash vs Qwen3.8-flash | 0.300 | 0.600 | 0.1550 | 15 | 6 | 0.4467 | 1.000 | 1.000 |
| deepseek-flash vs claude-haiku-5-5 | 0.600 | 0.400 | 1.0000 | 14 | 11 | 1.0000 | 0.917 | 1.000 |
| deepseek-flash vs gpt-5.4-nano | 0.050 | 0.025 | 1.0000 | 36 | 35 | 1.0000 | 1.000 | 1.000 |
| gpt-5.4-nano vs Qwen3.8-flash | 0.125 | 0.150 | 1.0000 | 21 | 28 | 1.0000 | 1.000 | 1.000 |
| gpt-5.4-nano vs claude-haiku-5-5 | 0.225 | 0.300 | 1.0000 | 21 | 26 | 1.0000 | 1.000 | 1.000 |
| gpt-5.4-nano vs deepseek-flash | 0.050 | 0.075 | 1.0000 | 21 | 29 | 1.0000 | 1.000 | 1.000 |
| POOLED_CROSSPLAY | 0.227 | 0.256 | 0.3270 | 270 | 260 | 0.5592 | 0.954 | 0.967 |

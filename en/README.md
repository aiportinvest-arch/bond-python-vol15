# Bond Investing: Hold Only What the Evidence Supports — Python Code Edition, Volume 14: the code

Author: Jason Lee. Experiment scripts and their outputs, one folder per chapter.

| Folder | Chapter | Scripts |
|---|---|---|
| `ch01/` | Chapter 1  A bond is a promise of cash flows: the product map | ch01_product_map.py, ch01_screen_check.py |
| `ch02/` | Chapter 2  Price and yield basics | ch02_curve_roll.py, ch02_price_at.py |
| `ch03/` | Chapter 3  Government, municipal and agency bonds, and Korean Treasury STRIPS | ch03_amort_strips.py, ch03_market_check.py |
| `ch04/` | Chapter 4  Callable and putable bonds, and OAS | ch04_engine_rules.py, ch04_tree_oas.py |
| `ch05/` | Chapter 5  Corporate and financial bonds and the credit spread | ch05_hazard_price.py, ch05_market_spread.py |
| `ch06/` | Chapter 6  Foreign bonds and currency hedging | ch06_hedge_synth.py, ch06_host.py, ch06_screen_fx.py |
| `ch07/` | Chapter 7  Inflation-linked bonds and floating-rate notes | ch07_host.py, ch07_linker_synth.py, ch07_market_frn.py |
| `ch08/` | Chapter 8  Perpetual hybrids, subordinated bonds and CoCos | ch08_host.py, ch08_screens.py, ch08_stack_synth.py |
| `ch09/` | Chapter 9  Convertible bonds | ch09_host.py, ch09_screen.py, ch09_tree_synth.py |
| `ch10/` | Chapter 10  Bonds with warrants (BW) and exchangeable bonds (EB) | ch10_bw_synth.py, ch10_host.py, ch10_screens.py |
| `ch11/` | Chapter 11  Redeemable Convertible Preferred (RCPS) and Convertible Preferred | ch11_rcps_synth.py, ch11_screen.py |
| `ch12/` | Chapter 12  Covered Bonds | ch12_cover_synth.py, ch12_screen.py |
| `ch13/` | Chapter 13  ELS and DLS: Autocall and Knock-In | ch13_els_synth.py, ch13_screen.py |
| `ch14/` | Chapter 14  Principal-Protected ELBs | ch14_elb_synth.py, ch14_screen.py |
| `ch15/` | Chapter 15  MBS and ABS: Prepayment and Tranches | ch15_abs_screen.py, ch15_mbs_synth.py |
| `ch16/` | Chapter 16  Synthetic CDOs and Tranches | ch16_engine_check.py, ch16_tranche.py |
| `ch17/` | Chapter 17  CDS and CDS Indices | ch17_cds_legs.py, ch17_kr_spread.py |
| `ch18/` | Chapter 18  CLNs, TRS, Nth-to-Default and Credit Swaptions | ch18_basket_mc.py, ch18_cln_nth.py |
| `ch19/` | Chapter 19  Interest Rate, Currency and Asset Swaps, and Rate Options | ch19_fx_cap.py, ch19_swap_asw.py |
| `ch20/` | Chapter 20  Treasury Futures and Repo | ch20_futures_real.py, ch20_hedge_repo.py |
| `ch21/` | Chapter 21  Interest-Rate Risk: Duration, Convexity and Curve Shocks | ch21_screen_host.py, ch21_shock_synth.py |
| `ch22/` | Chapter 22  Curve Risk: Principal Components (PCA) | ch22_jacobi_synth.py, ch22_pca_real.py |
| `ch23/` | Chapter 23  Credit Risk: Vasicek Worst-Case Default Rate and Credit VaR | ch23_mc50.py, ch23_vasicek_synth.py |
| `ch24/` | Chapter 24  Rating Migration and Credit VaR | ch24_migration_synth.py, ch24_screen.py |
| `ch25/` | Chapter 25  Liquidity and FX Risk | ch25_fx_hedge.py, ch25_liquidity_synth.py |
| `ch26/` | Chapter 26  Concentration, VaR and ES | ch26_etf_var.py, ch26_hhi_var_synth.py |
| `ch27/` | Chapter 27  Counterparty Risk: CVA and SA-CCR | ch27_cva_synth.py, ch27_saccr.py |
| `ch28/` | Chapter 28  Limit Management and Breach Reporting | ch28_edges.py, ch28_limits_synth.py |
| `ch29/` | Chapter 29  Barbell, Ladder, Bullet and Rebalancing | ch29_ladder_real.py, ch29_rebalance.py, ch29_structures_synth.py |
| `ch30/` | Chapter 30  Design by Regime and Type, with Cases | ch30_design_run.py, ch30_regime.py, ch30_types.py |
| `ch31/` | Chapter 31  Bond ETF Comparison and Baskets | ch31_basket.py, ch31_etf_data.py |
| `ch32/` | Chapter 32  Finding Issues and Valuing Your Holdings | ch32_holdings_synth.py, ch32_market.py, ch32_paste.py |
| `ch33/` | Chapter 33  Decomposing Return: Carry, Roll-Down, Rates and Spread | ch33_history.py, ch33_split_synth.py |
| `ch34/` | Chapter 34  Performance Attribution | ch34_benchmark.py, ch34_brinson_synth.py |
| `ch35/` | Chapter 35  Performance Evaluation and Fees | ch35_fee_synth.py, ch35_perf.py, ch35_report.py |
| `ch36/` | Chapter 36  Immunization and Liability Matching | ch36_immunize_synth.py, ch36_real_curve.py |
| `ch37/` | Chapter 37  Index Replication and Sampling | ch37_index_synth.py, ch37_real_etf.py |
| `ch38/` | Chapter 38  Evidence, Checks and Data Status | ch38_checks_synth.py, ch38_run_tests.py, ch38_status.py |
| `ch39/` | Chapter 39  The Common Frame and the Reading Order | ch39_frame.py, ch39_frame_synth.py |
| `ch40/` | Chapter 40  Finding Screens | ch40_index.py, ch40_links.py |
| `ch99/` |  | ch99_engine_usage.py |

## Running

Python 3.10 or later. Some scripts also use Node.js (on PATH, or set `NODE`).

```
python -B ch01/name.py
```

- Scripts that read `AIPORT_ROOT` (the site source folder) need the site source, which is not in this repository. Without the variable they print a note and exit; read the outputs in `out/` instead.
- Research and teaching results, not investment advice.

## License

MIT (LICENSE)

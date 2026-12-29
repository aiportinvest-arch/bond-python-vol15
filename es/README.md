# Inversión en bonos: incluya solo lo que la evidencia respalda — Edición de código en Python, tomo 14: el código

Autor: Jason Lee. Scripts de los experimentos y sus resultados, una carpeta por capítulo.

| Carpeta | Capítulo | Scripts |
|---|---|---|
| `ch01/` | Capítulo 1  Un bono es una promesa de flujos de efectivo: el mapa de productos | ch01_product_map.py, ch01_screen_check.py |
| `ch02/` | Capítulo 2  Fundamentos de precio y rendimiento | ch02_curve_roll.py, ch02_price_at.py |
| `ch03/` | Capítulo 3  Bonos del Tesoro, municipales y de agencias, y STRIPS del Tesoro coreano | ch03_amort_strips.py, ch03_market_check.py |
| `ch04/` | Capítulo 4  Bonos rescatables y con opción de venta, y el OAS | ch04_engine_rules.py, ch04_tree_oas.py |
| `ch05/` | Capítulo 5  Bonos corporativos y financieros y el diferencial de crédito | ch05_hazard_price.py, ch05_market_spread.py |
| `ch06/` | Capítulo 6  Bonos extranjeros y cobertura cambiaria | ch06_hedge_synth.py, ch06_host.py, ch06_screen_fx.py |
| `ch07/` | Capítulo 7  Bonos indexados a la inflación y bonos de tasa flotante | ch07_host.py, ch07_linker_synth.py, ch07_market_frn.py |
| `ch08/` | Capítulo 8  Capital híbrido perpetuo, bonos subordinados y CoCos | ch08_host.py, ch08_screens.py, ch08_stack_synth.py |
| `ch09/` | Capítulo 9  Bonos convertibles | ch09_host.py, ch09_screen.py, ch09_tree_synth.py |
| `ch10/` | Capítulo 10  Bonos con warrants (BW) y bonos canjeables (EB) | ch10_bw_synth.py, ch10_host.py, ch10_screens.py |
| `ch11/` | Capítulo 11  Preferentes convertibles rescatables (RCPS) y preferentes convertibles | ch11_rcps_synth.py, ch11_screen.py |
| `ch12/` | Capítulo 12  Bonos garantizados | ch12_cover_synth.py, ch12_screen.py |
| `ch13/` | Capítulo 13  ELS y DLS: rescate anticipado y knock-in | ch13_els_synth.py, ch13_screen.py |
| `ch14/` | Capítulo 14  ELB con capital protegido | ch14_elb_synth.py, ch14_screen.py |
| `ch15/` | Capítulo 15  MBS y ABS: prepago y tramos | ch15_abs_screen.py, ch15_mbs_synth.py |
| `ch16/` | Capítulo 16  CDO sintéticos y tramos | ch16_engine_check.py, ch16_tranche.py |
| `ch17/` | Capítulo 17  CDS e índices de CDS | ch17_cds_legs.py, ch17_kr_spread.py |
| `ch18/` | Capítulo 18  CLN, TRS, n-ésimo impago y swaptions de crédito | ch18_basket_mc.py, ch18_cln_nth.py |
| `ch19/` | Capítulo 19  Swaps de tasas, de divisas y de activos, y opciones de tasas | ch19_fx_cap.py, ch19_swap_asw.py |
| `ch20/` | Capítulo 20  Futuros de bonos del Tesoro y repo | ch20_futures_real.py, ch20_hedge_repo.py |
| `ch21/` | Capítulo 21  Riesgo de tasas: duración, convexidad y choques de curva | ch21_screen_host.py, ch21_shock_synth.py |
| `ch22/` | Capítulo 22  Riesgo de curva: componentes principales (PCA) | ch22_jacobi_synth.py, ch22_pca_real.py |
| `ch23/` | Capítulo 23  Riesgo de crédito: peor tasa de impago de Vasicek y VaR de crédito | ch23_mc50.py, ch23_vasicek_synth.py |
| `ch24/` | Capítulo 24  Migración de calificaciones y VaR de crédito | ch24_migration_synth.py, ch24_screen.py |
| `ch25/` | Capítulo 25  Riesgo de liquidez y riesgo cambiario | ch25_fx_hedge.py, ch25_liquidity_synth.py |
| `ch26/` | Capítulo 26  Concentración, VaR y ES | ch26_etf_var.py, ch26_hhi_var_synth.py |
| `ch27/` | Capítulo 27  Riesgo de contraparte: CVA y SA-CCR | ch27_cva_synth.py, ch27_saccr.py |
| `ch28/` | Capítulo 28  Gestión de límites e informe de incumplimientos | ch28_edges.py, ch28_limits_synth.py |
| `ch29/` | Capítulo 29  Barbell, escalera, bullet y rebalanceo | ch29_ladder_real.py, ch29_rebalance.py, ch29_structures_synth.py |
| `ch30/` | Capítulo 30  Diseño por régimen y por tipo, con casos | ch30_design_run.py, ch30_regime.py, ch30_types.py |
| `ch31/` | Capítulo 31  Comparación de ETF de bonos y canastas | ch31_basket.py, ch31_etf_data.py |
| `ch32/` | Capítulo 32  Buscar emisiones y valuar sus posiciones | ch32_holdings_synth.py, ch32_market.py, ch32_paste.py |
| `ch33/` | Capítulo 33  Descomponer el rendimiento: carry, roll-down, tasas y diferencial | ch33_history.py, ch33_split_synth.py |
| `ch34/` | Capítulo 34  Atribución de desempeño | ch34_benchmark.py, ch34_brinson_synth.py |
| `ch35/` | Capítulo 35  Evaluación del desempeño y comisiones | ch35_fee_synth.py, ch35_perf.py, ch35_report.py |
| `ch36/` | Capítulo 36  Inmunización y cobertura de pasivos | ch36_immunize_synth.py, ch36_real_curve.py |
| `ch37/` | Capítulo 37  Réplica de índices y muestreo | ch37_index_synth.py, ch37_real_etf.py |
| `ch38/` | Capítulo 38  Respaldo, verificación y estado de los datos | ch38_checks_synth.py, ch38_run_tests.py, ch38_status.py |
| `ch39/` | Capítulo 39  El marco común de las pantallas y el orden de lectura | ch39_frame.py, ch39_frame_synth.py |
| `ch40/` | Capítulo 40  Buscar pantallas | ch40_index.py, ch40_links.py |
| `ch99/` |  | ch99_engine_usage.py |

## Ejecución

Python 3.10 o posterior. Algunos scripts usan también Node.js (en el PATH, o defina `NODE`).

```
python -B ch01/name.py
```

- Los scripts que leen `AIPORT_ROOT` (la carpeta del código del sitio) necesitan ese código, que no está en este repositorio. Sin la variable muestran un aviso y terminan; lea entonces los resultados en `out/`.
- Resultados de investigación y enseñanza, no asesoría de inversión.

## Licencia

MIT (LICENSE)

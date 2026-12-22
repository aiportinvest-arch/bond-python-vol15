# 채권투자, 증거만큼만 담아라 — 파이썬 코드판 15권의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다.

## 구성

| 폴더 | 장 | 스크립트 |
|---|---|---|
| `ch01/` | 1장 채권은 약속의 현금흐름이다: 상품 지도 | ch01_product_map.py, ch01_screen_check.py |
| `ch02/` | 2장 가격·수익률의 기초 | ch02_curve_roll.py, ch02_price_at.py |
| `ch03/` | 3장 국채·지방채·특수채·국고채 STRIPS | ch03_amort_strips.py, ch03_market_check.py |
| `ch04/` | 4장 콜·풋부 채권과 OAS | ch04_engine_rules.py, ch04_tree_oas.py |
| `ch05/` | 5장 회사채·금융채와 신용 스프레드 | ch05_hazard_price.py, ch05_market_spread.py |
| `ch06/` | 6장 해외채권과 환헤지 | ch06_hedge_synth.py, ch06_host.py, ch06_screen_fx.py |
| `ch07/` | 7장 물가연동채와 변동금리채 | ch07_host.py, ch07_linker_synth.py, ch07_market_frn.py |
| `ch08/` | 8장 신종자본증권·후순위채·코코본드 | ch08_host.py, ch08_screens.py, ch08_stack_synth.py |
| `ch09/` | 9장 전환사채 | ch09_host.py, ch09_screen.py, ch09_tree_synth.py |
| `ch10/` | 10장 신주인수권부사채(BW)·교환사채(EB) | ch10_bw_synth.py, ch10_host.py, ch10_screens.py |
| `ch11/` | 11장 상환전환우선주(RCPS)·전환우선주 | ch11_rcps_synth.py, ch11_screen.py |
| `ch12/` | 12장 커버드본드 | ch12_cover_synth.py, ch12_screen.py |
| `ch13/` | 13장 ELS·DLS: 조기상환과 낙인 | ch13_els_synth.py, ch13_screen.py |
| `ch14/` | 14장 원금보장형 ELB | ch14_elb_synth.py, ch14_screen.py |
| `ch15/` | 15장 MBS·ABS: 조기상환과 트랜치 | ch15_abs_screen.py, ch15_mbs_synth.py |
| `ch16/` | 16장 합성 CDO와 트랑슈 | ch16_engine_check.py, ch16_tranche.py |
| `ch17/` | 17장 CDS와 CDS 지수 | ch17_cds_legs.py, ch17_kr_spread.py |
| `ch18/` | 18장 CLN·TRS·n번째 부도·크레딧 스왑션 | ch18_basket_mc.py, ch18_cln_nth.py |
| `ch19/` | 19장 금리스왑·통화스왑·자산스왑·금리옵션 | ch19_fx_cap.py, ch19_swap_asw.py |
| `ch20/` | 20장 국채선물과 레포 | ch20_futures_real.py, ch20_hedge_repo.py |
| `ch21/` | 21장 금리위험: 듀레이션·볼록성·곡선 충격 | ch21_screen_host.py, ch21_shock_synth.py |
| `ch22/` | 22장 곡선 위험: 주성분(PCA) | ch22_jacobi_synth.py, ch22_pca_real.py |
| `ch23/` | 23장 신용위험: 바시첵 최악 부도율과 신용 VaR | ch23_mc50.py, ch23_vasicek_synth.py |
| `ch24/` | 24장 등급 이동과 신용 VaR | ch24_migration_synth.py, ch24_screen.py |
| `ch25/` | 25장 유동성·환위험 | ch25_fx_hedge.py, ch25_liquidity_synth.py |
| `ch26/` | 26장 집중도와 VaR·ES | ch26_etf_var.py, ch26_hhi_var_synth.py |
| `ch27/` | 27장 상대방 위험: CVA와 SA-CCR | ch27_cva_synth.py, ch27_saccr.py |
| `ch28/` | 28장 한도 관리와 위반 보고 | ch28_edges.py, ch28_limits_synth.py |
| `ch29/` | 29장 바벨·사다리·불릿과 재조정 | ch29_ladder_real.py, ch29_rebalance.py, ch29_structures_synth.py |
| `ch30/` | 30장 국면별·유형별 설계와 사례 | ch30_design_run.py, ch30_regime.py, ch30_types.py |
| `ch31/` | 31장 채권 ETF 비교와 묶음 | ch31_basket.py, ch31_etf_data.py |
| `ch32/` | 32장 종목 찾기와 내 보유 평가 | ch32_holdings_synth.py, ch32_market.py, ch32_paste.py |
| `ch33/` | 33장 수익 분해: 캐리·롤다운·금리·스프레드 | ch33_history.py, ch33_split_synth.py |
| `ch34/` | 34장 성과 귀속 | ch34_benchmark.py, ch34_brinson_synth.py |
| `ch35/` | 35장 성과평가와 보수 | ch35_fee_synth.py, ch35_perf.py, ch35_report.py |
| `ch36/` | 36장 면역화와 부채 대응 | ch36_immunize_synth.py, ch36_real_curve.py |
| `ch37/` | 37장 지수 복제와 표본 추출 | ch37_index_synth.py, ch37_real_etf.py |
| `ch38/` | 38장 근거·검증과 자료 상태 | ch38_checks_synth.py, ch38_run_tests.py, ch38_status.py |
| `ch39/` | 39장 화면의 공통 틀과 읽는 순서 | ch39_frame.py, ch39_frame_synth.py |
| `ch40/` | 40장 화면 찾아보기 | ch40_index.py, ch40_links.py |
| `ch99/` | 부록: 엔진 이름 쓰임 세기 | ch99_engine_usage.py |

각 장 폴더의 `out/` 에 저자의 환경에서 실제로 돌려 얻은 출력이 있습니다.

## 실행

환경: Python 3.10 이상(저자 환경 3.13), numpy, pandas 2.2 이상. 일부 스크립트는 Node.js(저자 환경 v24)도 씁니다(`node` 가 PATH 에 있어야 함).

```
pip install -r requirements.txt
python -B ch06/ch06_hedge_synth.py
```

- 이름에 `_synth` 가 붙은 스크립트는 다른 자료 없이 돕니다. 숫자는 스크립트가 만드는 가상 자료이거나 설명용 가정입니다.
- 나머지 스크립트는 환경변수 `AIPORT_ROOT`(사이트 소스 루트: `site/`, `test/`, `batch/` 를 가진 폴더)를 지정해야 돕니다. 이 저장소에는 사이트 소스와 수집 자료가 들어 있지 않습니다. 변수가 없으면 안내 한 줄을 찍고 종료 코드 2 로 끝납니다. 이때는 각 `out/` 의 출력을 읽으십시오.
- 스크립트는 읽는 폴더에 쓰지 않습니다. `python -B` 로 돌리십시오.
- 과거 자료로 계산한 연구·교육용 결과이며 투자 권유가 아닙니다.

## 라이선스

MIT (LICENSE)

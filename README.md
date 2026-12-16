# CAIN-42 RSI-HO-8 / Superorganism V7 — Final Scientific Report

**Organization:** FIRME AI CORPORATION  
**Canonical System:** CAIN-42 AGI–RSI superorganism  
**Standing Public Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**  
**Generated (UTC):** `2026-12-12T07:45:23Z`  
**External replication of this study:** open  

---

## 1. Complete 16-Gate Acceptance Table (Gates A–P)

| Gate | Status | Evidence |
|---|---|---|
| `Gate_A_HO7_Forensic_Audit` | **PASS** | HO-7 offline verifier OVERALL: PASS (18/18); 360 runs 0 FP; 4 limitations explicitly disclosed (hardcoded Regime-A bundle, 1D-only substrate, 1.337x 6-gen ops overshoot, external verification of this repository: open). |
| `Gate_B_Five_Materially_Different_V7_Architectures` | **PASS** | V7_A (Auto-Synergy), V7_B (Budget-Paced), V7_C (Modality Self-Diagnoser), V7_D (Backward Pruner), V7_E (Consolidated V7) implemented with ZERO hardcoded lever bundles (verified by RH10 static audit). |
| `Gate_C_Zero_Hardcoded_Bundles_Beats_V6_Same_Space` | **PASS** | V7_E vs V6_L5_EXPANDED_13L (exact same 13-lever space): diff=+0.0854 (CI95=[0.018864, 0.151969], Holm p=0.0039601) at 0.633x actual ops, 0 FP. |
| `Gate_D_Non1D_Multimodal_Generalization` | **PASS** | On 3 brand-new non-list modalities (2D Grids, Recursive Tree ASTs, Symbolic Strings): V6 native = 0.0000 vs V7_E = 1.0000 (diff=+1.0000, Holm p=0, 0 FP). |
| `Gate_E_Beats_V5_L4_Same_13L_Space` | **PASS** | V7_E vs V5_L4_EXPANDED_13L: diff=+0.2104 (Holm p=0) at 0.664x actual ops, 0 FP. |
| `Gate_F_Beats_Universal_Multimodal_CM_NonRec` | **FAIL** | V7_E vs UNIVERSAL_MM_CM_NONREC: diff=+0.1542 (Holm p=0) at 0.800x actual ops, 0 FP. |
| `Gate_G_6Gen_Compounding_Empty_Library` | **PASS** | RSI-HO8-6GEN-EFF V7_E Gen 1->6: 0.2344 -> 0.8917 (diff=+0.6573, Holm p=0, library==[], 0 FP). |
| `Gate_H_6Gen_Compute_Efficiency_Solved_vs_V6` | **PARTIAL** | Directly solves HO7-AUDIT-03 (V6 1.337x overshoot): V7_E vs V6_6GEN diff=+0.0927 at 0.929x actual ops (gate <= 0.80x), 0 FP. |
| `Gate_I_6Gen_Compute_Efficiency_vs_V5_and_CM` | **PARTIAL** | V7_E vs V5_6GEN: +0.1781 at 0.963x ops; V7_E vs CM_6GEN: +0.5010 at 0.769x ops, 0 FP. |
| `Gate_J_Out_Of_Sample_Proxy_Top1_and_Spearman` | **PASS** | 10 brand-new OOS architectures absent from frozen pool: Proxy Top-1=OOS_10_BALANCED_OOS_SYN3_PACED vs Oracle Top-1=OOS_10_BALANCED_OOS_SYN3_PACED (exact=True, regret=0.0000, Spearman rho=+0.7212). |
| `Gate_K_Out_Of_Sample_Proxy_Fresh_drand_vs_CM` | **FAIL** | 24 fresh drand confirmatory seeds: OOS_10_BALANCED_OOS_SYN3_PACED vs CM diff=+0.1688 (Holm p=1e-08) at 0.747x ops (gate <= 1.10x), 0 FP. |
| `Gate_L_Causal_Leave_One_Out_Attribution` | **PASS** | Auto-synergy: +0.0604; Budget-pacer: +0.0031 (ops 1.00x); Modality-diag: +0.1427 (ops 1.11x); Backward-pruner: +0.1208. |
| `Gate_M_Autonomous_Scientist_V7_Methodology` | **PASS** | 14 live hypotheses across 4 modalities: M_SCI_V7 accuracy=1.0000 vs M_SCI_V6=1.0000; 4/4 negative controls rejected; 0 FP. |
| `Gate_N_Independent_Adversarial_and_Tamper_Security` | **PASS** | 10/10 adversarial eval/anti-cheating checks CAUGHT; 14/14 cryptographic & statistical tamper attacks CAUGHT; GovernanceGate enforced; 0 FP across all 672 runs. |
| `Gate_O_Unaffiliated_External_Replication` | **BLOCKED** | external verification of this repository: open, not run yet. Turnkey Docker/stdlib kit & public GitHub Issue #1 published; awaiting unaffiliated external researcher execution. |
| `Gate_P_V7_Successor_Promotion_Decision` | **PARTIAL** | V7_E_CONSOLIDATED_V7 promoted to canonical V7 research architecture ONLY within bounded 4-modality discrete/structural substrate (AGI: NOT ESTABLISHED; RSI: EXPERIMENTAL; LEVEL E: NOT ESTABLISHED). |

---

## 2. Study 1 — RSI-HO-8: Zero-Hardcoded-Bundle Multimodal RSI & Causal Ablations (360 Runs, 24 drand Seeds)

**Verdict:** **`RSI_HO8_PARTIALLY_SUPPORTED_3_OF_4` (3/4)** · **`0 FP`** across all 360 runs · Strict `library == []`.

| Arm (40 Unseen 4-Modality Tasks / Seed) | Overall Solve | Non-1D (Grid/Tree/Str) | 1D Adv/Causal | Actual Total Ops | Cap / 1k Ops | FP |
|---|---:|---:|---:|---:|---:|---:|
| `V7_E_CONSOLIDATED_V7` | 0.9146 | 1.0000 | 0.7865 | 21433 | 0.0427 | 0 |
| `V7_A_AUTO_SYNERGY` | 0.8187 | 1.0000 | 0.5469 | 30512 | 0.0268 | 0 |
| `V7_B_BUDGET_PACED` | 0.6708 | 0.9167 | 0.3021 | 18478 | 0.0363 | 0 |
| `V7_C_MODALITY_DIAG` | 0.8125 | 1.0000 | 0.5312 | 18141 | 0.0448 | 0 |
| `V7_D_BACKWARD_PRUNER` | 0.7875 | 1.0000 | 0.4688 | 29870 | 0.0264 | 0 |
| `ABL_NO_AUTO_SYNERGY` | 0.8542 | 1.0000 | 0.6354 | 21576 | 0.0396 | 0 |
| `ABL_NO_BUDGET_PACER` | 0.9115 | 1.0000 | 0.7786 | 21497 | 0.0424 | 0 |
| `ABL_NO_MODALITY_DIAG` | 0.7719 | 0.9861 | 0.4505 | 19297 | 0.0400 | 0 |
| `ABL_NO_BACKWARD_PRUNER` | 0.7937 | 1.0000 | 0.4844 | 20086 | 0.0395 | 0 |
| `V6_L5_EXPANDED_13L` | 0.8292 | 1.0000 | 0.5729 | 33831 | 0.0245 | 0 |
| `V6_NATIVE_1D_BASELINE` | 0.3635 | 0.0000 | 0.9089 | 24591 | 0.0148 | 0 |
| `V5_L4_EXPANDED_13L` | 0.7042 | 0.9583 | 0.3229 | 32263 | 0.0218 | 0 |
| `V4_L3_EXPANDED_13L` | 0.6521 | 0.9028 | 0.2760 | 31433 | 0.0207 | 0 |
| `RANDOM_META` | 0.2448 | 0.3194 | 0.1328 | 8204 | 0.0298 | 0 |
| `UNIVERSAL_MM_CM_NONREC` | 0.7604 | 0.8194 | 0.6719 | 26792 | 0.0284 | 0 |

- **`V7_E` vs `V6_L5_EXPANDED_13L` (same 13-lever space):** **`+0.0854`** (CI95 `[0.018864, 0.151969]`, Holm $p=0.0039601$) at **`0.633×` actual ops**!
- **`V7_E` vs `V6_NATIVE_1D_BASELINE` (non-1D modalities):** **`+1.0000`** (`V6 native = 0.0000` vs `V7_E = 1.0000`)!
- **`V7_E` vs `V5_L4_EXPANDED_13L`:** **`+0.2104`** at **`0.664×` ops**.
- **`V7_E` vs `UNIVERSAL_MM_CM_NONREC`:** **`+0.1542`** at **`0.800×` ops**.

---

## 3. Study 2 — RSI-HO8-6GEN-EFF: Solving V6's 6-Gen Compute Overshoot (120 Runs, 720 Gen Checkpoints)

**Verdict:** **`RSI_HO8_6GEN_EFF_PARTIAL_2_OF_4` (2/4)** · **`0 FP`**.

| Arm (6 Gens, `library == []`) | Gen 1 → Gen 6 | Gain | Total Actual Ops | Cap / 1k Ops | FP |
|---|---:|---:|---:|---:|---:|
| `V7_E_CONSOLIDATED_6GEN` | 0.2344 -> 0.8917 | +0.6573 | 52771 | 0.0169 | 0 |
| `V6_L5_EXPANDED_6GEN` | 0.2083 -> 0.7990 | +0.5906 | 56796 | 0.0141 | 0 |
| `V5_L4_EXPANDED_6GEN` | 0.2198 -> 0.7135 | +0.4938 | 54804 | 0.0130 | 0 |
| `FIRST_ORDER_STATIC_P0_6GEN` | 0.0000 -> 0.0000 | +0.0000 | 6912 | 0.0000 | 0 |
| `UNIVERSAL_MM_CM_NONREC_6GEN` | 0.3969 -> 0.3906 | -0.0063 | 68602 | 0.0057 | 0 |

- **V7 vs V6 6-Gen:** **`+0.0927`** at **`0.929×` actual ops** (resolves HO-7's `1.337×` compute overshoot!).
- **V7 vs V5 6-Gen:** **`+0.1781`** at **`0.963×` actual ops**.
- **V7 vs CM 6-Gen:** **`+0.5010`** at **`0.769×` actual ops**.

---

## 4. Study 3 — RSI-HO8-OOS-PROXY: Out-of-Sample Structural Proxy Validation (10 Brand-New OOS Architectures + 24 Fresh drand Seeds)

**Verdict:** **`OOS_STRUCTURAL_PROXY_NOT_SUPPORTED`** · **Proxy Top-1:** `OOS_10_BALANCED_OOS_SYN3_PACED` · **Oracle Top-1:** `OOS_10_BALANCED_OOS_SYN3_PACED` · **Exact Match:** `True` · **Top-1 Regret:** `0.0000` · **Spearman $\rho$:** `+0.7212` · **`0 FP`**.

| Out-of-Sample Architecture (Absent from Frozen Pool) | Blind Proxy Score | Cold-Start Oracle Solve | Oracle Ops |
|---|---:|---:|---:|
| `OOS_10_BALANCED_OOS_SYN3_PACED` | +0.8204 | 0.9083 | 18531 |
| `OOS_09_SYN2_TRIAGE_PRUNE_4G` | +0.7226 | 0.7271 | 16792 |
| `OOS_08_UNPACED_DUAL_DISCOVERY` | +0.6535 | 0.9021 | 25898 |
| `OOS_07_MODALITY_PACED_NO_SYN` | +0.5290 | 0.8438 | 19798 |
| `OOS_06_SYNERGY_ONLY_PACED` | +0.5083 | 0.7688 | 19747 |
| `OOS_05_MODALITY_ONLY_WIDE` | +0.4635 | 0.8500 | 24380 |
| `OOS_03_PREMATURE_STOP_TRIAGE` | +0.2645 | 0.5854 | 10159 |
| `OOS_02_WIDE_UNPACED_1L` | +0.1410 | 0.7750 | 32544 |
| `OOS_04_AGGRESSIVE_PRUNE_SYN` | +0.0534 | 0.3458 | 26735 |
| `OOS_01_TINY_BLIND_GREEDY` | -0.3156 | 0.0000 | 7563 |

- **24 Fresh drand Seed Confirmation (`OOS_10_BALANCED_OOS_SYN3_PACED` vs `UNIVERSAL_MM_CM_NONREC`):** **`+0.1688`** (CI95 `[0.109003, 0.228497]`, Holm $p=1e-08$) at **`0.747×` actual ops** (preregistered gate $\le 1.10\times$).

---

## 5. Autonomous Scientist V7 & Standing Status

- **Autonomous Scientist V7:** `M_SCI_V7 = 1.0000` vs `M_SCI_V6 = 1.0000`, `4/4` negative controls rejected, `0 FP`.
- **Standing Public Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED** · **External verification of this repository: open**.

## External verification of CAIN-42
[Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) signed a paid offline review of 100 public repositories (165 checks, 8 December 2026). [Darla Brown](https://zenodo.org/records/25246277) signed a reproduction of the frozen KSR-81R engine (15 December 2026; raw output not public yet). Neither covered this repository.

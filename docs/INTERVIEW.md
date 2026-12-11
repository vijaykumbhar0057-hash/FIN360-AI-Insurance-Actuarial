# Module 9 | Interview preparation and CV

## CV (use only after you can demonstrate the work)
**FIN360 AI — Insurance & Actuarial Analytics (Academic project)**
- Analysed published ICICI Lombard and LIC FY25–FY26 financial disclosures, insurance premiums, combined ratios, persistency and solvency.
- Modelled synthetic mortality-based premium pricing, claims frequency/severity, paid chain-ladder reserves and reinsurance stress scenarios.
- Applied agricultural sector knowledge to illustrative PMFBY yield-based claim, premium and subsidy calculations.
- Implemented AI-assisted Excel, Python and SQL analytics; compared Monte Carlo reinsurance outcomes and synthetic anomaly detection against control rules.

Add Power BI only after local native refresh, save and verification. Never claim to have worked for the insurers, priced real policies or conducted real fraud investigations.

## 60-second introduction (adapt to role and genuine experience)
I have completed B.Sc. (Hons.) Agriculture and am pursuing postgraduate studies in finance at Welingkar. I am interested in finance, risk management and insurance analytics. Through FIN360 AI, I have developed and executed AI-assisted academic case studies combining published financial information with clearly labelled hypothetical scenarios. In the insurance module I analysed ICICI Lombard and LIC results and studied premium pricing, claims reserving, solvency and reinsurance. My agriculture background helped me understand seasonal crop risk and PMFBY yield-based claims. I used Excel, Python and SQL to reconcile calculations and compare conventional controls with machine-learning models. I want to apply this foundation in an entry-level finance or risk role, learn the firm's actual processes and build practical expertise.

## Technical questions and follow-ups

1. **What is insurance?** It pools risks, transferring specified loss exposure to an insurer in exchange for premium, subject to contract. **Cross: Does all loss get reimbursed?** No, policy limits, exclusions, deductibles and eligibility apply.
2. **Life versus general insurance?** Life products cover death, survival or longevity depending on terms; general insurance covers non-life risks. **Cross: Is health always a life product?** No, health can be offered by non-life and standalone health insurers and certain permitted products; classification depends on product and regulation.
3. **What is underwriting?** Assessing, selecting and pricing risk within underwriting policy. **Cross: Is an anomaly a reason for automatic rejection?** No, verify evidence and applicable procedures first.
4. **Written vs earned premium?** Written records premium contracted; earned reflects coverage already provided. **Cross:** A one-year policy with ₹12,000 and three months elapsed, straight-line earning? ₹3,000 earned, ₹9,000 unearned, under this simplified assumption.
5. **Claims paid vs incurred?** Paid is cash disbursed; incurred includes movement in unpaid claim provisions. **Cross:** Paid ₹100, closing reserve ₹60, opening ₹40? Incurred ₹120, all else equal.
6. **What is a deductible?** First eligible loss borne by insured. **Cross:** ₹80k bill, ₹10k deductible, 20% coinsurance? ₹56k insurer payment, assuming ₹100k limit and no other terms.
7. **What is qx?** Conditional death probability given survival at age x. **Cross:** Why multiply by survival? To convert conditional to unconditional death probability for the original cohort.
8. **How do you compute survival?** Multiply successive (1−qx) values. **Cross:** q1=.0015, q2=.00162? Survival after two years .9985×.99838=.99688243.
9. **What is actuarial equivalence?** Expected present value of premium income equals expected present value of benefits for net pricing. **Cross:** Why discount? To recognize timing and assumed time value of money.
10. **Net vs gross premium?** Net funds expected benefits; gross adds expenses and margins. **Cross:** Net ₹2,774.56, fixed expense ₹300, total premium loads 20%? Gross ₹3,843.20 approximately.
11. **Why annuity due?** Premium assumed paid at start of each year while alive. **Cross:** Benefit timing? Death benefit assumed at year-end; actual timing may differ.
12. **Where did mortality data come from?** Synthetic curve for learning. **Cross:** Can you quote actual term premium? No, need approved pricing, underwriting and relevant mortality data.
13. **Frequency vs severity?** Frequency = count/exposure; severity = cost/count. **Cross:** Motor example .15×₹35k? ₹5,250 pure premium per policy-year.
14. **What is a loss ratio?** Incurred claims / earned premium on comparable basis. **Cross:** Why not divide paid losses by written premium? Timing and accounting basis mismatch.
15. **What is combined ratio?** Loss plus expense ratios. **Cross:** Does ratio above 100% always imply net loss? No, investment income and other items can support PAT; denominator conventions also vary.
16. **What is a claim reserve?** Estimate of liability for unpaid claims. **Cross:** Is the paid chain-ladder result IBNR alone? No, it estimates total unpaid; need case reserves to isolate IBNR.
17. **Explain chain ladder.** Use cumulative historical development patterns to project ultimate claims. **Cross:** First factor 3,970,000 / 2,620,000 =1.515267.
18. **What is CDF?** Product of remaining development factors. **Cross:** 2025 paid ₹900k, CDF 2.026377? Ultimate ₹1.824m, reserve ₹0.924m approx.
19. **Why not use zeros for future triangle cells?** Missing future periods are unobserved, not zero payments. **Cross:** Why tail factor 1? Simplifying assumption; mature data is insufficient to estimate further tail.
20. **What is solvency?** Available financial resources relative to required capital under a defined framework. **Cross:** Your base proxy? ₹250L / ₹150L =1.667x; not a statutory calculation.
21. **What is reinsurance?** Insurer transfers specified risk to reinsurer. **Cross:** Quota share vs excess of loss? Proportional share vs loss above retention up to limit.
22. **What is ceding commission?** Reinsurer pays commission against ceded premium per contract. **Cross:** 30% quota share on ₹207L premium, 20% commission? ₹12.42L.
23. **Explain XOL recovery.** min(max(loss−retention,0),limit). **Cross:** ₹300k loss, ₹50k retention, ₹150k limit? ₹150k recovered; insurer retains ₹150k before treaty premium.
24. **How does PMFBY yield loss work?** Basic widespread loss is linked to notified insurance-unit yield shortfall relative to threshold, multiplied by sum insured. **Cross:** Threshold 1696, actual 1250, SI ₹100k? ₹26,297.17 illustrative claim.
25. **What is basis risk?** Index payout may not match an individual's actual loss. **Cross:** Does crop insurance always pay for individual farm yield shortfall? Not under the area-based basic formula; specific add-on covers and notifications matter.
26. **What is Monte Carlo simulation?** Repeated sampling from assumed distributions to examine a range of outcomes. **Cross:** Why paired gross and net paths? Same underlying losses isolate treaty effect.
27. **What is compound loss?** Sum of random individual losses over random count. **Cross:** Expected claim count 15, severity ₹35k? Expected aggregate ₹525k.
28. **What is P99?** Empirical cost exceeded by roughly 1% of simulated observations. **Cross:** Is it a guaranteed maximum? No, tail losses can exceed it; sample and assumptions limited.
29. **Why reinsurance in your model?** Hypothetical XOL raises mean cost but lowers P99. **Cross:** Is the treaty optimal? No, no optimisation, regulatory capital or real market pricing.
30. **What is K-means?** Clustering by nearest centroid based on features; distance can be an anomaly score. **Cross:** Why validation threshold? Avoid selecting threshold on untouched test.
31. **Precision and recall?** Precision TP/(TP+FP), recall TP/(TP+FN). **Cross:** TP24 FP5 FN11? Precision 82.76%, recall 68.57%, F1 75%.
32. **Why do rules beat ML here?** Labels were injected based on those patterns, so rules directly match known exceptions. **Cross:** Can you claim 100% fraud accuracy? No, labels are synthetic, not adjudicated real fraud.
33. **What is LIC persistency?** Proportion of qualifying business continuing at stated durations under disclosed methodology. **Cross:** Why 61-month premium persistency fell? The data show a decline but no causal proof; investigate retention and product mix.
34. **What is VNB?** Estimated discounted shareholder value of new business under specified actuarial assumptions. **Cross:** Is VNB PAT? No, measures different economics and timing.
35. **What is your validation approach?** Independent formulas, accounting identities, input checks, test cases and cached Excel reconciliation. **Cross:** Did you validate live Power BI? Only after local refresh; structural tests do not establish native runtime success.
36. **How do SQL and Excel fit?** SQL queries stored analytics; Excel supports independent deterministic schedules. **Cross:** Does an Excel change update Python? No, separate workflows, regenerate and revalidate.

## HR questions
- **Why insurance?** Insurance combines financial analysis, risk, customer protection and sector knowledge. My agriculture degree helps me understand crop and rural income uncertainty; my finance education and projects help me analyse premium, claims and profitability. I want to learn actual underwriting and claims processes.
- **Why hire you?** I can demonstrate structured financial calculations and explain assumptions, limitations and controls. I am a fresher in actuarial work, so I would follow established procedures and learn from qualified professionals.
- **How do you handle an error?** Reproduce it, isolate the failed assumption or calculation, correct it, rerun tests and document the change. Do not report the result until validated.
- **What if a customer disputes a claim?** Listen, explain policy terms in plain language, review documents, follow escalation and grievance mechanisms; avoid unsupported promises.
- **Did you independently write every line of the project?** I used AI-assisted development, ran and reviewed the models, and am learning the calculations. I can demonstrate the implemented outputs and explain limitations. Do not claim unassisted work if it was assisted.

## Five-minute project demo
0:00–0:45: Research scope, actual company figures vs synthetic cases. 0:45–1:30: Mortality schedule and level premium. 1:30–2:15: Chain-ladder factor and reserve. 2:15–3:00: PMFBY soybean threshold and claim. 3:00–3:45: Reinsurance mean vs tail cost. 3:45–4:30: ML confusion matrix and baseline limitations. 4:30–5:00: Excel validation, SQL output and Power BI report (after verified locally); explain that this is an educational project, not actual actuarial advice.

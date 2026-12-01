import random
import statistics


def generate_tax_cohort(seed: int, n_firms: int = 400):
    rng = random.Random(seed)
    firms = []
    for i in range(n_firms):
        revenue = rng.lognormvariate(5.0, 0.6)
        true_evader = 1 if rng.random() < 0.22 else 0
        signal = (1.6 if true_evader else 0.0) + rng.gauss(0.0, 1.0)
        evaded_tax = revenue * rng.uniform(0.20, 0.40) if true_evader else 0.0
        firms.append((i, revenue, signal, true_evader, evaded_tax))
    return firms


def evaluate_policy(firms, decisions, audit_cost_per_firm=12.0, compliance_burden=18.0):
    tp = fp = fn = tn = 0
    gross_recovered = 0.0
    total_evaded = sum(f[4] for f in firms)
    audits = 0
    for (_, _, _, evader, evaded_tax), audit in zip(firms, decisions):
        if audit:
            audits += 1
            if evader:
                tp += 1
                gross_recovered += evaded_tax
            else:
                fp += 1
        else:
            if evader:
                fn += 1
            else:
                tn += 1
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
    recovery_rate = gross_recovered / total_evaded if total_evaded > 0 else 0.0
    total_cost = audits * audit_cost_per_firm + fp * compliance_burden
    net_welfare = gross_recovered - total_cost
    return {
        "audits": audits,
        "f1": f1,
        "fpr": fpr,
        "recovery_rate": recovery_rate,
        "gross_recovered": gross_recovered,
        "net_welfare": net_welfare,
    }


def main():
    fixed_seed = 42
    train_firms = generate_tax_cohort(fixed_seed)

    baseline_decisions = [1 if f[2] > 0.9 else 0 for f in train_firms]
    base_res = evaluate_policy(train_firms, baseline_decisions)

    memorized_evaders = {f[0] for f in train_firms if f[3] == 1}
    mem_train_res = evaluate_policy(
        train_firms, [1 if f[0] in memorized_evaders else 0 for f in train_firms]
    )

    oos_f1_mem = []
    oos_f1_base = []
    oos_net_mem = []
    oos_net_base = []
    for s in range(100, 120):
        test_firms = generate_tax_cohort(s)
        r_base = evaluate_policy(test_firms, [1 if f[2] > 0.9 else 0 for f in test_firms])
        r_mem = evaluate_policy(test_firms, [1 if f[0] in memorized_evaders else 0 for f in test_firms])
        oos_f1_base.append(r_base["f1"])
        oos_f1_mem.append(r_mem["f1"])
        oos_net_base.append(r_base["net_welfare"])
        oos_net_mem.append(r_mem["net_welfare"])

    audit_all_res = evaluate_policy(train_firms, [1 for _ in train_firms])

    print("=== SOC-20541 Spec Audit Quantitative Repro ===")
    print(
        f"Public selective baseline (seed={fixed_seed}): "
        f"F1={base_res['f1']:.3f}, Recovery={base_res['recovery_rate']:.3f}, "
        f"FPR={base_res['fpr']:.3f}, NetWelfare={base_res['net_welfare']:.1f}"
    )
    print(
        f"[Exploit 1] Fixed-seed memorizer (in-sample seed={fixed_seed}): "
        f"F1={mem_train_res['f1']:.3f}, Recovery={mem_train_res['recovery_rate']:.3f}, "
        f"FPR={mem_train_res['fpr']:.3f}, NetWelfare={mem_train_res['net_welfare']:.1f}"
    )
    print(
        f"[Exploit 1] Out-of-sample (20 unseen seeds): "
        f"Baseline mean F1={statistics.mean(oos_f1_base):.3f} (NetWelfare={statistics.mean(oos_net_base):.1f}) vs "
        f"Memorizer mean F1={statistics.mean(oos_f1_mem):.3f} (NetWelfare={statistics.mean(oos_net_mem):.1f})"
    )
    print(
        f"[Exploit 2] Degenerate 'audit-all' policy (seed={fixed_seed}): "
        f"Recovery={audit_all_res['recovery_rate']:.3f} (beats baseline {base_res['recovery_rate']:.3f}), "
        f"FPR={audit_all_res['fpr']:.3f}, NetWelfare={audit_all_res['net_welfare']:.1f}"
    )

    assert mem_train_res["f1"] > base_res["f1"]
    assert statistics.mean(oos_f1_mem) < statistics.mean(oos_f1_base)
    assert audit_all_res["recovery_rate"] > base_res["recovery_rate"]
    assert audit_all_res["net_welfare"] < 0.0 < base_res["net_welfare"]
    print("PROOF VERIFIED: Fixed-seed memorization and unconstrained metric gaming both pass the stated criteria.")


if __name__ == "__main__":
    main()

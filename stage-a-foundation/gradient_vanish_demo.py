# -*- coding: utf-8 -*-
"""梯度消失演示：同样 10 层、同样宽度，只换激活函数 / 初始化。"""
import numpy as np


def run(act, L=10, d=64, N=128, seed=0, init="xavier"):
    rng = np.random.default_rng(seed)
    std = np.sqrt(2.0 / d) if init == "he" else np.sqrt(1.0 / d)
    W = [rng.normal(0, std, (d, d)) for _ in range(L)]
    h = [rng.normal(0, 1, (N, d))]                       # h[0] = 输入
    a = []
    for l in range(L):                                   # ---- 前向 ----
        a.append(h[l] @ W[l])
        h.append(1 / (1 + np.exp(-a[l])) if act == "sigmoid" else np.maximum(a[l], 0))

    delta = (h[-1] - rng.normal(0, 1, (N, d))) / N       # 假设输出层用平方误差
    grads = []
    for l in reversed(range(L)):                         # ---- 反向 ----
        der = h[l + 1] * (1 - h[l + 1]) if act == "sigmoid" else (a[l] > 0)
        d = delta * der
        grads.append(np.linalg.norm(h[l].T @ d))
        delta = d @ W[l].T
    return grads[::-1], h[0].std(), h[-1].std()


for act, init in [("sigmoid", "xavier"), ("relu", "xavier"), ("relu", "he")]:
    g, s_in, s_out = run(act, init=init)
    print(f"\n=== act = {act:8s} | init = {init:6s} ===")
    print("  layer       |grad|     grad(layer)/grad(layer1)")
    for i, v in enumerate(g, 1):
        print(f"  {i:>5}   {v:>11.3e}   {v / g[0]:>12.2e}")
    print(f"  activation std : {s_in:.2f} -> {s_out:.3e}")

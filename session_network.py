"""Online three-way forecast for a one-session trade, independent of rule selection."""
import numpy as np


class SessionNetwork:
    """Small tanh residual over a running categorical base rate."""
    def __init__(self, width):
        self.w = np.random.default_rng(303).normal(0, width**-0.5, (width, 8))
        self.v = np.zeros((8, 3))
        self.count = np.ones(3)

    def predict(self, x):
        base = self.count / self.count.sum()
        logits = np.log(base) + np.tanh(x @ self.w) @ self.v
        prob = np.exp(logits - logits.max())
        return prob / prob.sum(), base

    def observe(self, x, label):
        error = self.predict(x)[0]
        error[label] -= 1
        h = np.tanh(x @ self.w)
        grad = (self.v @ error) * (1 - h*h)
        self.v -= .01 * np.outer(h, error)
        self.w -= .01 * np.outer(x, grad)
        self.count[label] += 1


def forecast(features, available, long_net, short_net):
    """Features must be known by close i-2. Never observe labels from i-1 or i."""
    x = np.asarray(features, float)
    ok = np.asarray(available, bool)
    a, b = np.asarray(long_net), np.asarray(short_net)
    if x.ndim != 2 or any(t.shape != (len(x),) for t in (a, b, ok)):
        raise ValueError("Mismatched session arrays")
    if not all(np.isfinite(t).all() for t in (a, b, x)) or ((a > 0) & (b > 0) & ok).any():
        raise ValueError("Invalid features or incompatible trade outcomes")
    labels = np.where(a > 0, 0, np.where(b > 0, 1, 2))
    net = SessionNetwork(x.shape[1])
    p, base = np.empty((2, len(x), 3))
    history = np.zeros(len(x), int)
    for i, row in enumerate(x):
        if i >= 2 and ok[i-2]:
            net.observe(x[i-2], labels[i-2])
        p[i], base[i] = net.predict(row)
        history[i] = int(net.count.sum()) - 3
    return p, base, history


def scores(p, base, y):
    """Binary side diagnostics. Last four columns are proper losses."""
    def loss(q):
        return (q-y)**2, -np.where(y, np.log(q), np.log1p(-q))
    return np.column_stack((p, y, *loss(p), *loss(base)))

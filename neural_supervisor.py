"""Four-output CPU regressor. Only search-period records enter fit()."""
import numpy as np

METRICS = ("score", "risk", "sharpe_per_bar", "win_share")


def features(rules):
    return np.array([[int(kind == "ma"), a / 40, b / 50, int(kind == "breakout")]
                     for kind, a, b in rules], dtype=float)


class NeuralNetwork:
    def __init__(self, seed=42, state=None, *, encoder=features, width=4, metrics=METRICS):
        self.encoder = encoder
        self.metrics = metrics
        if state is not None:
            self.params = [np.array(p) for p in state]
            return
        rng = np.random.default_rng(seed)
        self.params = []
        for m, n in [(width, 96), (96, 96), (96, 4)]:
            self.params.extend([rng.normal(0, (2 / (m+n))**0.5, (m, n)), np.zeros(n)])

    def forward(self, x):
        w, b, v, c, u, d = self.params
        h = np.tanh(x @ w + b)
        k = np.tanh(h @ v + c)
        return h, k, k @ u + d

    def predict(self, rules):
        return self.forward(self.encoder(rules))[-1]

    def fit(self, rows, epochs=50):
        rows = [r for r in rows if r["eligible"]]
        if len(rows) < 2:
            return {"samples": len(rows), "epochs": 0}
        x = self.encoder([r["rule"] for r in rows])
        y = np.array([[r[m] for m in self.metrics] for r in rows])
        # Larger predictions are better. Risk is a positive drawdown magnitude.
        y = (y - y.mean(0)) / np.maximum(y.std(0), 1e-8)
        y[:, 1] *= -1
        before = float(np.mean((self.forward(x)[-1] - y)**2))
        w, b, v, c, u, d = self.params
        for _ in range(epochs):
            h, k, out = self.forward(x)
            error = (out - y) / len(x)
            dk = (error @ u.T) * (1 - k*k)
            dh = (dk @ v.T) * (1 - h*h)
            for weight, bias, inputs, grad in [(w,b,x,dh), (v,c,h,dk), (u,d,k,error)]:
                weight -= 0.04 * (inputs.T @ grad)
                bias -= 0.04 * grad.sum(0)
        return dict(samples=len(rows), epochs=epochs, mse_before=before,
                    mse_after=float(np.mean((self.forward(x)[-1] - y)**2)))

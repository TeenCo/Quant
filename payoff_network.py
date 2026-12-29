"""Online neural conditional distribution for net trade payoffs in basis points."""
import numpy as np

# Every bucket stores frequency and two moments, including the open-ended tails.
EDGES = np.array([-500., -200., -100., -50., -20., -5., 0., 5., 20., 50., 100., 200., 500.])
CENTERS = np.array([-750., -350., -150., -75., -35., -12., -2.5, 0.,
                    2.5, 12., 35., 75., 150., 350., 750.])


class PayoffNetwork:
    """Fixed nonlinear encoder and associative readout. No loss or reward search."""
    def __init__(self, width):
        self.w = np.random.default_rng(606).normal(0, width**-.5, (width, 24))
        self.mass = np.zeros((49, 3, len(CENTERS)))
        self.events = np.zeros(49)
        self.n = 0

    def encode(self, x):
        if not np.isfinite(x).all():
            raise ValueError("Nonfinite neural input")
        h = np.tanh(np.asarray(x) @ self.w)
        return np.r_[1., (1+h)**2, (1-h)**2]

    def observe(self, x, net_bps, adverse):
        if not np.isfinite(net_bps) or adverse not in (0,1):
            raise ValueError("Invalid completed trade")
        h = self.encode(x)
        k = int(np.searchsorted(EDGES, net_bps)) + int(net_bps >= 0)
        self.mass[:, :, k] += h[:, None] * np.array([1., net_bps, net_bps**2])
        self.events += h * adverse
        self.n += 1

    def predict(self, x, baseline=False):
        h = self.encode(x)
        if baseline:
            h[1:] = 0
        # Normalize the readout before adding a symmetric one-observation prior.
        stats = (h @ self.mass.reshape(49,-1)).reshape(3,-1)
        scale = self.n / stats[0].sum() if self.n else 1.
        freq, first, second = stats * scale
        prior = 1 / len(CENTERS)
        prob = (freq + prior) / (self.n + 1)
        mean = (first + prior * CENTERS) / (freq + prior)
        ev = float(prob @ mean)
        var = (second.sum() + np.mean(CENTERS**2)) / (self.n + 1) - ev**2
        win, loss = CENTERS > 0, CENTERS < 0
        pw, pl = prob[win].sum(), prob[loss].sum()
        gain = (prob[win] @ mean[win]) / pw
        pain = -(prob[loss] @ mean[loss]) / pl
        q = mean[np.searchsorted(np.cumsum(prob), [.05,.5,.95])]
        return dict(history=self.n, p_win=float(pw), p_loss=float(pl), p_flat=float(prob[7]),
                    win_bps=float(gain), loss_bps=float(pain), rr=float(gain/pain),
                    ev_bps=ev, uncertainty_bps=float(np.sqrt(max(var, 0))),
                    p_adverse=float((scale * (h @ self.events) + .5)/(self.n+1)),
                    q05_bps=float(q[0]), q50_bps=float(q[1]), q95_bps=float(q[2]),
                    probabilities=prob.tolist(), conditional_bps=mean.tolist())


def losses(f, net_bps, adverse):
    y = float(net_bps > 0)
    return dict(brier=(f['p_win']-y)**2, adverse_brier=(f['p_adverse']-adverse)**2,
                ev_abs_error=abs(f['ev_bps']-net_bps),
                log_loss=float(-np.log(f['p_win'] if y else 1-f['p_win'])),
                interval_hit=float(f['q05_bps'] <= net_bps <= f['q95_bps']))


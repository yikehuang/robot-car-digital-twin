"""Compact ReLU adaptation of the INT304 report's AdvancedNumpyMLP excerpt."""
import numpy as np


class MLP:
    def __init__(self, dims, dropout=0., l2=0., seed=42):
        if not 0 <= dropout < 1:
            raise ValueError("Dropout must be in [0, 1)")
        self.rng = np.random.default_rng(seed)
        self.dropout, self.l2 = dropout, l2
        self.params = []
        for a, b in zip(dims, dims[1:]):
            self.params.extend([self.rng.normal(0, np.sqrt(2/a), (a, b)), np.zeros(b)])
        self.first = [np.zeros_like(p) for p in self.params]
        self.second = [np.zeros_like(p) for p in self.params]
        self.step = 0

    def forward(self, x, training=False):
        cache = []
        for i in range(0, len(self.params), 2):
            z = x @ self.params[i] + self.params[i+1]
            if i == len(self.params)-2:
                logits = np.exp(z-z.max(axis=1, keepdims=True))
                cache.append((x, None))
                return logits / logits.sum(axis=1, keepdims=True), cache
            mask = (z > 0).astype(float)
            if training and self.dropout:
                mask *= (self.rng.random(z.shape) >= self.dropout) / (1-self.dropout)
            cache.append((x, mask))
            x = z * mask

    def train_batch(self, x, labels, rate=0.001):
        probs, cache = self.forward(x, training=True)
        delta = (probs - np.eye(probs.shape[1])[labels]) / len(labels)
        gradients = [None] * len(self.params)
        for layer in reversed(range(len(cache))):
            inputs, mask = cache[layer]
            if mask is not None:
                delta *= mask
            w = self.params[2*layer]
            gradients[2*layer] = inputs.T @ delta + self.l2*w
            gradients[2*layer+1] = delta.sum(axis=0)
            delta = delta @ w.T
        self.step += 1
        for i, grad in enumerate(gradients):
            self.first[i] = 0.9*self.first[i] + 0.1*grad
            self.second[i] = 0.999*self.second[i] + 0.001*grad**2
            m = self.first[i] / (1-0.9**self.step)
            v = self.second[i] / (1-0.999**self.step)
            self.params[i] -= rate*m/(np.sqrt(v)+1e-8)


if __name__ == "__main__":
    # Synthetic smoke test only. This does not measure CIFAR-10 accuracy.
    x = np.array([[-1., -1.], [1., -1.], [-1., 1.], [1., 1.]])
    y = np.array([0, 1, 1, 0])
    net = MLP([2, 16, 8, 2], dropout=0.1)
    for _ in range(300):
        net.train_batch(x, y, 0.01)
    p, _ = net.forward(x)
    assert np.allclose(p.sum(axis=1), 1) and np.array_equal(p.argmax(axis=1), y)
    print("Synthetic XOR predictions", p.argmax(axis=1))

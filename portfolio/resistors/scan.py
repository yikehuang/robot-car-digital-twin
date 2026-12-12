"""Illustrate multi-line colour transitions on an aligned RGB body crop.

This standalone portfolio example is independent of the team's detector.
Intervals represent strong edges, not classified bands.
"""
import numpy as np


def boundaries(lab, threshold=20, votes=6):
    """Return x indices of consensus edges in a float CIELAB image."""
    h, w, channels = lab.shape
    if h < 22 or w < 2 or channels != 3:
        raise ValueError("Expected an aligned H x W x 3 crop at least 22 x 2")
    lines = np.linspace(h // 4, 3 * h // 4, 11, dtype=int)
    differences = np.diff(lab[lines].astype(float), axis=1)
    strong = np.linalg.norm(differences, axis=2) >= threshold
    return np.flatnonzero(strong.sum(axis=0) >= votes) + 1


if __name__ == "__main__":
    import sys
    if len(sys.argv) == 1:
        crop = np.full((40, 80, 3), [70., 0., 0.])
        crop[:, 12:18, 0] = 20
        crop[:, 48:55, 0] = 30
        crop[10, 30:40, 0] = 5
        assert boundaries(crop).tolist() == [12, 18, 48, 55]
        print("Synthetic check passed: four edges, two stripes")
    else:
        import cv2
        image = cv2.imread(sys.argv[1])
        if image is None:
            raise SystemExit("Cannot read crop")
        lab = cv2.cvtColor(image.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)
        print("Candidate edge columns:", boundaries(lab).tolist())

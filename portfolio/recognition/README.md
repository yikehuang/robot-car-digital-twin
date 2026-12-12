# INT304 · Image classification and open-set recognition | 开集识别

I compared a NumPy MLP with a PCA and RBF-SVM pipeline on CIFAR-10. In the separate open-set experiment, the model could reject an input instead of assigning it to a vehicle class.

| Closed-set model | Test accuracy | Macro F1 |
| --- | ---: | ---: |
| Baseline MLP | 46.63% | 46.37% |
| MLP with two hidden layers, Adam, dropout and training flips | 58.66% | 58.41% |
| RBF SVM with PCA | 47.34% | 47.38% |

The open-set classifier recognised 58.13% of known vehicle images correctly and rejected 69.87% of animal images. Its overall accuracy was 65.17%. The training procedure included examples from the outside group, so rejection performance is specific to this split.

## Source · 代码与复现范围

The report preserves the original NumPy classifier in screenshots. Read the six consecutive excerpts below.

[Class definition](source/011.png) · [Initialisation](source/012.png) · [Forward pass](source/013.png) · [Adam](source/014.png) · [Backpropagation](source/015.png) · [Training loop excerpt](source/016.png)

[mlp.py](mlp.py) is a compact runnable adaptation of the ReLU path. It covers dropout, backpropagation, weight decay and Adam. Run `python mlp.py` with NumPy to fit a small XOR example. The synthetic check exercises the code independently of the archived CIFAR-10 results.

原报告保留了部分源码截图。公开脚本复现了网络核心计算，未打包 CIFAR-10 数据或原始训练 Notebook。

[All projects](../)

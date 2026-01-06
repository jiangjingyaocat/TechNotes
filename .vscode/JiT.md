---
UID: 20251204150853
tags: 
created: 2025-12-04
---
## Abstract
## Introduction
## On Prediction Outputs of Diffusion Models

$\epsilon$ 噪声 $\varepsilon \sim p_{\text{noise}}(\epsilon) \quad (\text{e.g., } \epsilon \sim \mathcal{N}(0, I)).$

$x \sim $ 干净样本 $x \sim p_{\text{data}}(x)$

$v$ 流速

$\epsilon\sim \mathcal{N}(0, I)$  服从均值为 0、协方差矩阵为单位矩阵 I 的多维高斯分布。

$z_t$ 是一个噪声样本，一个插值:$z_t = a_t x + b_t\epsilon$
$a_t = t, b_t = 1 - t , t \sim[0, 1] $
$z_t = t x + (1-t)\epsilon$

$\text{logit}(t) \sim \mathcal{N}(\mu, \sigma^2).$ 对数正态分布

流速$v$被定义为$z$的时间导数
$v_t = \frac{dz_t}{dt} = a'_t x + b'_t \epsilon.$
$v = x - \epsilon.$

根据流的模型最小化一个损失函数：


$$
\mathcal{L} = \mathbb{E}_{t,x,\varepsilon} \| v_\theta(z_t, t) - v \|^2,
$$ 
## “Just Image Transformers” for Diffusion
## Comparisons
## Discussion and Conclusion
## Implementation Details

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
\mathcal{L} = \mathbb{E}_{t,x,\epsilon} \| v_\theta(z_t, t) - v \|^2,
$$ 

$v_\theta$ 是由参数$\theta$参数化的函数。通常$v_\theta$是网络的输出：$v_\theta = \text{net}_\theta(z_t, t)$

$$
\frac{dz_t}{dt} = v_\theta(z_t, t),
$$
噪声样本通过一个常微分求解器来求近似解实现。

3个输出，3个损失函数，求解方式不同

根据流形假设 ,数据 $x$倾向于存在于低维流形中,而噪声 $\epsilon$和速度 $v$ 则位于流形之外。让网络直接预测干净数据 $x$应该更易于处理。

实际验证假设

让gpt帮我这个智力低下的硕士生讲了，
三者都用同样的损失函数 v-loss 来训练
当生成器输出维度 D 很大时，只有 x-prediction 还能生成合理的样本
真实数据其实是低维的（d=2），所以即使生成器在高维空间中丢掉了一些信息，x-prediction 也能抓住真正有用的低维结构。
under-complete（欠拟合） MLP 对 x-prediction 影响小，对 ε-/v-prediction 影响大

## “Just Image Transformers” for Diffusion

基于上述的分析，实验仅使用x预测让其高效预测

## Comparisons
## Discussion and Conclusion
## Implementation Details

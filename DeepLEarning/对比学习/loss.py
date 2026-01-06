# 对比学习的代码
# 根据supconloss的代码和 constractive的代码修改


import torch
import torch.nn as nn

import torch.nn as nn
import torch.nn.functional as F
from torch.nn.utils.rnn import pack_padded_sequence
import collections
import math

class WeightedContrastiveSupConLoss(torch.nn.Module):
    """
    combination of ConstrastiveLoss and SupConLoss, with additional weight for 2 classes.
    Main idea and computation flow derived from SupConLoss.
    euclidean_distance from ConstrastiveLoss.
    """
    def __init__(self, temperature=0.07, contrast_mode='one',
                    base_temperature=0.07):
        super(SupConLoss, self).__init__()
        # contrast_mode 决定用哪个view作为 anchor,如果有数据增强，可以选择all，目前没有数据增强，选择one
        # view 代表一个数据的不同表示。数据本身作为一个view，1种数据增强方法就有1个view
        self.temperature = temperature
        self.contrast_mode = contrast_mode
        self.base_temperature = base_temperature

    def forward(self, features, labels=None, mask=None):
        """
        features:从projection_head得到的特征
        labels:标签
        mask:用来标记正负样本对,是一个[batchsize, batchsize]的掩码矩阵，
        mask[i,j]=0表示样本i和样本j是正样本对,mask[i,j]=1表示样本i和样本j是负样本对
        mask[i,i]对角线上的需要去掉，因为样本和自己的对比没有意义,是两个完全一样的数据
        """
        batch_size,n_views,D = features.shape
        #  n_views = 1 + 数据增强方式数
        #  features.shape = [B, n_views, D],期望的输入形状是[B, n_views, D],3维的tensor。如果不是3dimension，转成3dimension
        if len(features.shape) > 3:
            features = features.view(features.shape[0], features.shape[1], -1)
        # B
        batch_size = features.shape[0]
        # labels.shape = [B] -> [B, 1]
        labels = labels.contiguous().view(-1, 1)
        # mask.shape = [B, B]
        mask = torch.eq(labels, labels.T).float()
        # contrast_count = n_views,对比个数=视角数量
        contrast_count = features.shape[1]
        # torch.unbind(features, dim=1) 将 [batch_size, n_views, dim] 沿 n_views 拆成 n_views 个形状为 [bsz, dim] 的张量列表。
        # 把这 n_views 个 [bsz, dim] 沿 batch 维拼成 [bsz * n_views, dim]，contrast_feature。  目前的使用方式是 n_views = 1
        # 这是所有视角的“库”，用于与 anchor 做点积。
       
        #  contrast_mode 决定用哪个视角作为 anchor：
        #'one'：只用每个样本的第一个视角作为 anchor，anchor_feature 形状为 [bsz, dim]，anchor_count=1。
        contrast_feature = torch.cat(torch.unbind(features, dim=1), dim=0)
        if self.contrast_mode == 'one':
            anchor_feature = features[:, 0]
            anchor_count = 1
        
        # compute logits
        #  # compute logits
        # 计算 logits（相似度 / 点积）并做温度缩放
        # 	•	torch.matmul(anchor_feature, contrast_feature.T)：
        # 对每个 anchor 与所有 contrast_feature 做内积，
        # 得到形状 [anchor_count * bsz, contrast_count * bsz] 的相似度矩阵（
        # 如果 anchor_count=1，就是 [bsz, bsz*n_views]）。
        	# •	除以 self.temperature：softmax 前常见的温度缩放（temperature 越小，分布越“尖锐”）。

        anchor_dot_contrast = torch.div(
            torch.matmul(anchor_feature, contrast_feature.T),
            self.temperature)
        # for numerical stability
        logits_max, _ = torch.max(anchor_dot_contrast, dim=1, keepdim=True)
        logits = anchor_dot_contrast - logits_max.detach()

        # tile mask
        mask = mask.repeat(anchor_count, contrast_count)
        # mask-out self-contrast cases
        logits_mask = torch.scatter(
            torch.ones_like(mask),
            1,
            torch.arange(batch_size * anchor_count).view(-1, 1),
            0
        )
        mask = mask * logits_mask

        # compute log_prob
        exp_logits = torch.exp(logits) * logits_mask
        log_prob = logits - torch.log(exp_logits.sum(1, keepdim=True))

        # compute mean of log-likelihood over positive
        # modified to handle edge cases when there is no positive pair
        # for an anchor point. 
        # Edge case e.g.:- 
        # features of shape: [4,1,...]
        # labels:            [0,1,1,2]
        # loss before mean:  [nan, ..., ..., nan] 
        mask_pos_pairs = mask.sum(1)
        mask_pos_pairs = torch.where(mask_pos_pairs < 1e-6, 1, mask_pos_pairs)
        mean_log_prob_pos = (mask * log_prob).sum(1) / mask_pos_pairs

        # loss
        loss = - (self.temperature / self.base_temperature) * mean_log_prob_pos
        loss = loss.view(anchor_count, batch_size).mean()

        return loss



        if self.contrast_mode == 'one':
            anchor_feature = features[:, 0]
            anchor_count = 1
        elif self.contrast_mode == 'all':
            anchor_feature = contrast_feature
            anchor_count = contrast_count
            raise ValueError('Unknown mode: {}'.format(self.contrast_mode))

       
        anchor_dot_contrast = torch.div(
            torch.matmul(anchor_feature, contrast_feature.T),
            self.temperature)
        
        # for numerical stability
        
        # 数值稳定性处理（减去每行最大值）
        # 为避免指数计算时溢出（exp 大数），每行减去该行最大值（logits_max），detach() 确保不影响梯度流到 logits_max 的计算路径。
        # 这是 softmax/log-sum-exp 的标准数值稳定技巧。

        logits_max, _ = torch.max(anchor_dot_contrast, dim=1, keepdim=True)
        logits = anchor_dot_contrast - logits_max.detach()
        
        #  扩展 mask（与 anchor/contrast 的重复数量对齐）并去掉 self-contrast（自身与自身）
        contrast_count = features.shape[1]
        # tile mask
        # 原始 mask 是 [bsz, bsz]（表示样本级别的标签相等关系）。
        # 但当前 logits 的列是 bsz * contrast_count（所有视角串联），
        # 行是 bsz * anchor_count（所有 anchors），
        # 因此需要把 mask 扩展为 [bsz*anchor_count, bsz*contrast_count]：
        # 在行上重复 anchor_count 次、在列上重复 contrast_count 次，从而对齐到 logits 的 shape。

        mask = mask.repeat(anchor_count, contrast_count)
        # mask-out self-contrast cases
        # logits_mask 用来把“自己与自己”的位置屏蔽（即在 softmax normalization 时不把自己的相似度计入分母/正样本集合）。
        # torch.scatter(..., 1, indices, 0)：在每一行的对应列位置放 0，从而把自己对应的位置置为 0；其余位置为1。

        logits_mask = torch.scatter(
            # 	torch.ones_like(mask) 建一个和 mask 同形状的 1 张量。
            torch.ones_like(mask),
            1,
            # 生成每个 anchor 对应的“自身”列索引（假设 contrast_feature 的排列与 anchor 排列一致时）。
            torch.arange(batch_size * anchor_count).view(-1, 1),
            0
        )
        # 最终 mask = mask * logits_mask：把不能作为 positive 的位置（包括不同 label 或 self）置 0；只有真正的正样本位置为1。
        mask = mask * logits_mask
        # 上述 logits_mask 的正确性取决于 contrast_feature 拼接顺序与 anchor_feature 的排列一致性（即当 anchor_count>1 时，anchor 的行顺序应与 contrast 的列顺序相对应），这是常见实现方式，但要小心 torch.cat 的具体顺序是否与索引对应

        # compute log_prob
        # 计算对数概率
        # 先对 logits 做指数，再乘以 logits_mask 把被屏蔽的位置（包括 self）置为0，避免它们参与归一化。
        exp_logits = torch.exp(logits) * logits_mask
        # 对每一行求和，得到分母（注意已经排除了 self）
        log_prob = logits - torch.log(exp_logits.sum(1, keepdim=True))

        # compute mean of log-likelihood over positive
        # modified to handle edge cases when there is no positive pair
        # for an anchor point. 
        # Edge case e.g.:- 
        # features of shape: [4,1,...]
        # labels:            [0,1,1,2]
        # loss before mean:  [nan, ..., ..., nan] 
        # 按正样本掩码求平均对数似然（处理没有正样本的边缘情况）
        # 每个 anchor 有多少正样本对（在扩展后尺度上）。可能为 0（例如某个类别在 batch 中只出现一次且 self 被 mask 掉）。
        #了避免除以0，将0替换为1（这样 (mask * log_prob).sum(1) 对应项也会是0，从而 mean_log_prob_pos 为0，而不是 NaN）。
        # mean_log_prob_pos：对每个 anchor，把所有正样本位置的 log_prob 求和再除以正样本个数，得到该 anchor 的平均正样本 log 概率（即平均 log-likelihood over positives）。
        mask_pos_pairs = mask.sum(1)
        mask_pos_pairs = torch.where(mask_pos_pairs < 1e-6, 1, mask_pos_pairs)
        mean_log_prob_pos = (mask * log_prob).sum(1) / mask_pos_pairs
        # 损失计算与缩放（最终输出）
        """ 
        对每个 anchor 计算的负对数似然乘以一个缩放因子：-(temperature / base_temperature) * mean_log_prob_pos。
            •	self.temperature：前面做过除法，因此这里再乘回一个比例是实现 SupCon 论文中给出的缩放因子（base_temperature 常用于与论文中参数一致的归一化）。
            •	loss.view(anchor_count, batch_size).mean()：把每个 anchor 的 loss reshape 成 [anchor_count, batch_size]，然后对所有 anchor 和样本求平均，得到标量损失。
            •	如果 contrast_mode='one'，则 anchor_count=1，此 reshape 为 [1, bsz]，等同于对 batch 求平均。
            •	如果 contrast_mode='all'，所有视角的 anchors 都被平均。
        """
        # loss
        loss = - (self.temperature / self.base_temperature) * mean_log_prob_pos
        loss = loss.view(anchor_count, batch_size).mean()
        return loss
    # 根据这个改就可以了







class ContrastiveLoss(torch.nn.Module):
    """
    Contrastive loss function.
    Based on: http://yann.lecun.com/exdb/publis/pdf/hadsell-chopra-lecun-06.pdf
    """
    def __init__(self, margin=10.0):
        super(ContrastiveLoss, self).__init__()
        self.margin = margin

    def forward(self, output1, output2, label):
        euclidean_distance = F.pairwise_distance(output1, output2, keepdim=True)
        loss_contrastive = torch.mean((1-label) * torch.pow(euclidean_distance, 2) +
                                      (label) * torch.pow(torch.clamp(self.margin - euclidean_distance, min=0.0), 2))
        return loss_contrastive
    


class SupConLoss(nn.Module):
    """Supervised Contrastive Learning: https://arxiv.org/pdf/2004.11362.pdf.
    It also supports the unsupervised contrastive loss in SimCLR"""
    def __init__(self, temperature=0.07, contrast_mode='all',
                 base_temperature=0.07):
        super(SupConLoss, self).__init__()
        self.temperature = temperature
        self.contrast_mode = contrast_mode
        self.base_temperature = base_temperature

    def forward(self, features, labels=None, mask=None):
        """
        features:从projection_head得到的特征
        labels:标签
        mask:用来标记正负样本对
        """
        device = (torch.device('cuda')
                  if features.is_cuda
                  else torch.device('cpu'))

        if len(features.shape) < 3:
            raise ValueError('`features` needs to be [bsz, n_views, ...],'
                             'at least 3 dimensions are required')
        if len(features.shape) > 3:
            features = features.view(features.shape[0], features.shape[1], -1)

        batch_size = features.shape[0]
        if labels is not None and mask is not None:
            raise ValueError('Cannot define both `labels` and `mask`')
        elif labels is None and mask is None:
            mask = torch.eye(batch_size, dtype=torch.float32)
        elif labels is not None:
            labels = labels.contiguous().view(-1, 1)
            if labels.shape[0] != batch_size:
                raise ValueError('Num of labels does not match num of features')
            mask = torch.eq(labels, labels.T).float()
        else:
            mask = mask.float()

        contrast_count = features.shape[1]
        contrast_feature = torch.cat(torch.unbind(features, dim=1), dim=0)
        if self.contrast_mode == 'one':
            anchor_feature = features[:, 0]
            anchor_count = 1
        elif self.contrast_mode == 'all':
            anchor_feature = contrast_feature
            anchor_count = contrast_count
        else:
            raise ValueError('Unknown mode: {}'.format(self.contrast_mode))

        # compute logits
        anchor_dot_contrast = torch.div(
            torch.matmul(anchor_feature, contrast_feature.T),
            self.temperature)
        # for numerical stability
        logits_max, _ = torch.max(anchor_dot_contrast, dim=1, keepdim=True)
        logits = anchor_dot_contrast - logits_max.detach()

        # tile mask
        mask = mask.repeat(anchor_count, contrast_count)
        # mask-out self-contrast cases
        logits_mask = torch.scatter(
            torch.ones_like(mask),
            1,
            torch.arange(batch_size * anchor_count).view(-1, 1),
            0
        )
        mask = mask * logits_mask

        # compute log_prob
        exp_logits = torch.exp(logits) * logits_mask
        log_prob = logits - torch.log(exp_logits.sum(1, keepdim=True))

        # compute mean of log-likelihood over positive
        # modified to handle edge cases when there is no positive pair
        # for an anchor point. 
        # Edge case e.g.:- 
        # features of shape: [4,1,...]
        # labels:            [0,1,1,2]
        # loss before mean:  [nan, ..., ..., nan] 
        mask_pos_pairs = mask.sum(1)
        mask_pos_pairs = torch.where(mask_pos_pairs < 1e-6, 1, mask_pos_pairs)
        mean_log_prob_pos = (mask * log_prob).sum(1) / mask_pos_pairs

        # loss
        loss = - (self.temperature / self.base_temperature) * mean_log_prob_pos
        loss = loss.view(anchor_count, batch_size).mean()

        return loss


"""
Author: Yonglong Tian (yonglong@mit.edu)
Date: May 07, 2020
"""
from __future__ import print_function

import torch
import torch.nn as nn
#  分别需要文本特征和motion特征，两个模态的特征
#  文本特征转为tokenid序列
text = clip.tokenize(text_data_input, truncate=True).to(cfg.device)
#  不训练这个提取编码器的文本特征，所以不需要计算梯度，就是冻结这个编码器
with torch.no_grad():
    text_features = clip_model.encode_text(text)

# motion特征，这个是需要训练的
motion_features = model(traj_input)
#  获取batch_size   
batch_size = motion_features.shape[0]
# 构造正样本
# text_features[i] ↔ motion_features[i] 是同一个样本；所以是正样本对。pos_labels = 0 表示“匹配”。
# 都构造正样本对。
# 难点还是在于：怎么构造正样本对？一般来说是通过数据增强构造正样本对的。怎么构造正样本对？
# 这个需要单独写一个方法？
# 正样本对的构造：在一个batchsize内，首先找到类别相等的样本，然后在相同类别样本的位置进行随机打乱，然后构造正样本对。
# 负样本对的构造：把不同类别的随机筛选出来，然后在不同类别样本的位置进行随机打乱，然后构造负样本对，问题是这样不一定能用到所有的正负样本,这样会对最终的模型有什么影响吗？。
'''Positive pairs'''
pos_labels = torch.zeros(batch_size).to(cfg.device)
loss_pos = contrastive_loss(text_features, motion_features, pos_labels)

'''Negative Pairs, shifting index'''
# neg_labels = torch.ones(batch_size).to(cfg.device)
# shift = np.random.randint(0, batch_size-1)
new_idx = np.arange(0, batch_size)
np.random.shuffle(new_idx)

mis_motion_features = motion_features.clone()[new_idx]

mis_encodes = batch['one_hot_real_data_encode'].clone()[new_idx]
right_encodes = batch['one_hot_real_data_encode'].clone()
mask = (mis_encodes - right_encodes).abs().sum(1)
mask = (mask != 0).float().to(cfg.device)

pos_num = mask.shape[0] + (1-mask).sum().item()
neg_num = mask.sum().item()
# 跨模态的这个对比学习正负样本是根据text和motion匹配
loss_neg = contrastive_loss(text_features, mis_motion_features, mask)

if neg_num == 0:
    losses = loss_pos
    continue
else:
    losses = loss_pos + (pos_num/neg_num)*loss_neg
    
class ContrastiveLoss(torch.nn.Module):
    """
    Contrastive loss function.
    Based on: http://yann.lecun.com/exdb/publis/pdf/hadsell-chopra-lecun-06.pdf
    """
    def __init__(self, margin=10.0):
        super(ContrastiveLoss, self).__init__()
        self.margin = margin

    def forward(self, output1, output2, label):
        euclidean_distance = F.pairwise_distance(output1, output2, keepdim=True)
        loss_contrastive = torch.mean((1-label) * torch.pow(euclidean_distance, 2) +
                                      (label) * torch.pow(torch.clamp(self.margin - euclidean_distance, min=0.0), 2))
        return loss_contrastive


class SupConLoss(nn.Module):
    """Supervised Contrastive Learning: https://arxiv.org/pdf/2004.11362.pdf.
    It also supports the unsupervised contrastive loss in SimCLR"""
    def __init__(self, temperature=0.07, contrast_mode='all',
                 base_temperature=0.07):
        super(SupConLoss, self).__init__()
        self.temperature = temperature
        self.contrast_mode = contrast_mode
        self.base_temperature = base_temperature

    def forward(self, features, labels=None):
        """
        features:从projection_head得到的特征
        labels:标签
        mask:用来标记正负样本对

        构造n_views
        features = model(images)
        f1, f2 = torch.split(features, [bsz, bsz], dim=0)
        features = torch.cat([f1.unsqueeze(1), f2.unsqueeze(1)], dim=1)
        把batchsize拆分成两组视角，分别是原始的锚点和增强后的特征，这个是正样本对
        如果不搞这个，那么就只有一个锚点，然后手动设置正负样本对
        现在的方法就不好用了，因为现在没有增强的视角了，假设有曾倩特征的视角，看看这个正负对是怎么构造的？
        试一下CTO给的哪个constractiveloss的方法
        """
        #  features.shape = [B, 2, D]
        #  对比学习需要至少3个维度  batchsize, n_views, feature_dim
        #  这个n_views 在输入loss函数之前就构造好了
        if len(features.shape) < 3:
            raise ValueError('`features` needs to be [bsz, n_views, ...],'
                             'at least 3 dimensions are required')
        if len(features.shape) > 3:
            #  展平成[bsz, n_views, feature_dim]。
            features = features.view(features.shape[0], features.shape[1], -1)
        #  features.shape = [B, 2, D]
        #  labels.shape = [B]   labels.shape = [B]
        batch_size = features.shape[0]
        if labels is not None:
            labels = labels.contiguous().view(-1, 1)
            if labels.shape[0] != batch_size:
                raise ValueError('Num of labels does not match num of features')
            # 构造一个 [bsz, bsz] 的掩码矩阵，
            # mask[i,j]=1 表示样本 i 与样本 j 属于同一类别（正样本），否则为0。
            # 注意这里的 mask 还没有和 n_views 维度结合。
            mask = torch.eq(labels, labels.T).float()
        
        # contrast_count= n_views，就是对比视角，有1个数据增强就有2个视角，那么这里就是2
        contrast_count = features.shape[1]
        # 将 [bsz, n_views, dim] 沿 n_views 拆成 n_views 个形状为 [bsz, dim] 的张量列表。
        # 把这 n_views 个 [bsz, dim] 沿 batch 维拼成 [bsz * n_views, dim]，称为 contrast_feature。
        # 这是所有视角的“库”，用于与 anchor 做点积。
        # 常见用法：如果 n_views=2，
        # contrast_feature = [f1_1, f2_1, …, f1_bsz, f2_bsz]
        # （先把每个视角的整个 batch 串起来）。
        contrast_feature = torch.cat(torch.unbind(features, dim=1), dim=0)
        #  contrast_mode 决定用哪个视角作为 anchor：
	# •	'one'：只用每个样本的第一个视角作为 anchor，anchor_feature 形状为 [bsz, dim]，anchor_count=1。
# 	•	'all'：把所有视角都当作 anchor，即 anchor_feature 直接设为 contrast_feature（形状 [bsz*n_views, dim]），anchor_count = n_views。这种策略会把每个视角都作为一个独立的 anchor，计算更多对比项。
# 	•	这个选择影响后面 mask 的 tile、以及 loss 的最终 reshape。

        if self.contrast_mode == 'one':
            anchor_feature = features[:, 0]
            anchor_count = 1
        elif self.contrast_mode == 'all':
            anchor_feature = contrast_feature
            anchor_count = contrast_count
            raise ValueError('Unknown mode: {}'.format(self.contrast_mode))

        # compute logits
        # 计算 logits（相似度 / 点积）并做温度缩放
        # 	•	torch.matmul(anchor_feature, contrast_feature.T)：
        # 对每个 anchor 与所有 contrast_feature 做内积，
        # 得到形状 [anchor_count * bsz, contrast_count * bsz] 的相似度矩阵（
        # 如果 anchor_count=1，就是 [bsz, bsz*n_views]）。
        	# •	除以 self.temperature：softmax 前常见的温度缩放（temperature 越小，分布越“尖锐”）。

        anchor_dot_contrast = torch.div(
            torch.matmul(anchor_feature, contrast_feature.T),
            self.temperature)
        
        # for numerical stability
        
        # 数值稳定性处理（减去每行最大值）
        # 为避免指数计算时溢出（exp 大数），每行减去该行最大值（logits_max），detach() 确保不影响梯度流到 logits_max 的计算路径。
        # 这是 softmax/log-sum-exp 的标准数值稳定技巧。

        logits_max, _ = torch.max(anchor_dot_contrast, dim=1, keepdim=True)
        logits = anchor_dot_contrast - logits_max.detach()
        
        #  扩展 mask（与 anchor/contrast 的重复数量对齐）并去掉 self-contrast（自身与自身）
        contrast_count = features.shape[1]
        # tile mask
        # 原始 mask 是 [bsz, bsz]（表示样本级别的标签相等关系）。
        # 但当前 logits 的列是 bsz * contrast_count（所有视角串联），
        # 行是 bsz * anchor_count（所有 anchors），
        # 因此需要把 mask 扩展为 [bsz*anchor_count, bsz*contrast_count]：
        # 在行上重复 anchor_count 次、在列上重复 contrast_count 次，从而对齐到 logits 的 shape。

        mask = mask.repeat(anchor_count, contrast_count)
        # mask-out self-contrast cases
        # logits_mask 用来把“自己与自己”的位置屏蔽（即在 softmax normalization 时不把自己的相似度计入分母/正样本集合）。
        # torch.scatter(..., 1, indices, 0)：在每一行的对应列位置放 0，从而把自己对应的位置置为 0；其余位置为1。

        logits_mask = torch.scatter(
            # 	torch.ones_like(mask) 建一个和 mask 同形状的 1 张量。
            torch.ones_like(mask),
            1,
            # 生成每个 anchor 对应的“自身”列索引（假设 contrast_feature 的排列与 anchor 排列一致时）。
            torch.arange(batch_size * anchor_count).view(-1, 1),
            0
        )
        # 最终 mask = mask * logits_mask：把不能作为 positive 的位置（包括不同 label 或 self）置 0；只有真正的正样本位置为1。
        mask = mask * logits_mask
        # 上述 logits_mask 的正确性取决于 contrast_feature 拼接顺序与 anchor_feature 的排列一致性（即当 anchor_count>1 时，anchor 的行顺序应与 contrast 的列顺序相对应），这是常见实现方式，但要小心 torch.cat 的具体顺序是否与索引对应

        # compute log_prob
        # 计算对数概率
        # 先对 logits 做指数，再乘以 logits_mask 把被屏蔽的位置（包括 self）置为0，避免它们参与归一化。
        exp_logits = torch.exp(logits) * logits_mask
        # 对每一行求和，得到分母（注意已经排除了 self）
        log_prob = logits - torch.log(exp_logits.sum(1, keepdim=True))

        # compute mean of log-likelihood over positive
        # modified to handle edge cases when there is no positive pair
        # for an anchor point. 
        # Edge case e.g.:- 
        # features of shape: [4,1,...]
        # labels:            [0,1,1,2]
        # loss before mean:  [nan, ..., ..., nan] 
        # 按正样本掩码求平均对数似然（处理没有正样本的边缘情况）
        # 每个 anchor 有多少正样本对（在扩展后尺度上）。可能为 0（例如某个类别在 batch 中只出现一次且 self 被 mask 掉）。
        #了避免除以0，将0替换为1（这样 (mask * log_prob).sum(1) 对应项也会是0，从而 mean_log_prob_pos 为0，而不是 NaN）。
        # mean_log_prob_pos：对每个 anchor，把所有正样本位置的 log_prob 求和再除以正样本个数，得到该 anchor 的平均正样本 log 概率（即平均 log-likelihood over positives）。
        mask_pos_pairs = mask.sum(1)
        mask_pos_pairs = torch.where(mask_pos_pairs < 1e-6, 1, mask_pos_pairs)
        mean_log_prob_pos = (mask * log_prob).sum(1) / mask_pos_pairs
        # 损失计算与缩放（最终输出）
        """ 
        对每个 anchor 计算的负对数似然乘以一个缩放因子：-(temperature / base_temperature) * mean_log_prob_pos。
            •	self.temperature：前面做过除法，因此这里再乘回一个比例是实现 SupCon 论文中给出的缩放因子（base_temperature 常用于与论文中参数一致的归一化）。
            •	loss.view(anchor_count, batch_size).mean()：把每个 anchor 的 loss reshape 成 [anchor_count, batch_size]，然后对所有 anchor 和样本求平均，得到标量损失。
            •	如果 contrast_mode='one'，则 anchor_count=1，此 reshape 为 [1, bsz]，等同于对 batch 求平均。
            •	如果 contrast_mode='all'，所有视角的 anchors 都被平均。
        """
        # loss
        loss = - (self.temperature / self.base_temperature) * mean_log_prob_pos
        loss = loss.view(anchor_count, batch_size).mean()
        return loss
    # 根据这个改就可以了



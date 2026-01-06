---
UID: 20251105121823
tags: 
created: 2025-11-05
---
# INTRODUCTION
目前amp已经集成到torch中，自动混合精度示例见[Automatic Mixed Precision examples — PyTorch 2.9 documentation](https://docs.pytorch.org/docs/stable/notes/amp_examples.html#amp-examples)

```
# Creates model and optimizer in default precision
model = Net().cuda()
optimizer = optim.SGD(model.parameters(), ...)

# Creates a GradScaler once at the beginning of training.
scaler = GradScaler()

for epoch in epochs:
    for input, target in data:
        optimizer.zero_grad()

        # Runs the forward pass with autocasting.
        with autocast(device_type='cuda', dtype=torch.float16):
            output = model(input)
            loss = loss_fn(output, target)

        # Scales loss.  Calls backward() on scaled loss to create scaled gradients.
        # Backward passes under autocast are not recommended.
        # Backward ops run in the same dtype autocast chose for corresponding forward ops.
        scaler.scale(loss).backward()

        # scaler.step() first unscales the gradients of the optimizer's assigned params.
        # If these gradients do not contain infs or NaNs, optimizer.step() is then called,
        # otherwise, optimizer.step() is skipped.
        scaler.step(optimizer)

        # Updates the scale for next iteration.
        scaler.update()
```

# installation
根据 [GitHub - NVIDIA/apex: A PyTorch Extension: Tools for easy mixed precision and distributed training in Pytorch](https://github.com/NVIDIA/apex) 

可以使用Ninja加速编译
```
git clone https://github.com/NVIDIA/apex
cd apex
# Build with core extensions (cpp and cuda)
APEX_CPP_EXT=1 APEX_CUDA_EXT=1 pip install -v --no-build-isolation .

# To build with additional extensions, specify them with environment variables
APEX_CPP_EXT=1 APEX_CUDA_EXT=1 APEX_FAST_MULTIHEAD_ATTN=1 APEX_FUSED_CONV_BIAS_RELU=1 pip install -v --no-build-isolation .

# To build all contrib extensions at once
APEX_CPP_EXT=1 APEX_CUDA_EXT=1 APEX_ALL_CONTRIB_EXT=1 pip install -v --no-build-isolation .
```
如果服务器上下载不下来，可以先下载到本地电脑上，然后打包传过去

```
git clone https://github.com/NVIDIA/apex
tar -czvf apex.tar.gz apex
scp apex.tar.gz user@server:/home/user
```
在服务器上打开终端
```
tar -xzvf apex.tar.gz
cd apex
```
# apex.amp

根据[apex.amp — Apex 0.1.0 documentation](https://nvidia.github.io/apex/amp.html)所述，仅用3行就可以实现训练加速。


step1:
```
from apex import amp
```
在顶部导入包
step2:
```
model, optimizer = amp.initialize(model, optimizer, opt_level="O1")
```
"O1" 是推荐的混合精度模式（自动判断哪些层适合半精度、哪些保持全精度）
step3:
```
with amp.scale_loss(loss, optimizer) as scaled_loss:
    scaled_loss.backward()
```
修改反向传播部分
# REFERENCE
[Apex (A PyTorch Extension) — Apex 0.1.0 documentation](https://nvidia.github.io/apex/)
[GitHub - NVIDIA/apex: A PyTorch Extension: Tools for easy mixed precision and distributed training in Pytorch](https://github.com/NVIDIA/apex)



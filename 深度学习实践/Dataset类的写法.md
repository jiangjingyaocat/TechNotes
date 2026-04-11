
## 用处

Dataset类负责取数据，取数据的方法为__getitem__()，需要继承torch.utils.data.Dataset类


1. __init__

负责：
	•	数据路径/索引加载（文件列表、标注等）
	•	预处理参数（transform、augment等）
	•	初始化缓存（可选）


2. __len__

返回：
	•	数据集大小（样本数量）

3. __getitem__(self, idx)

负责：
	•	根据 idx 读取样本
	•	数据解码（图像、文本等）
	•	标签读取
	•	数据增强 / transform
	•	返回模型需要的格式（tensor / dict）


实现一个Dataset类需要如下结构


```python
import os
from torch.utils.data import Dataset
from PIL import Image

class CustomDataset(Dataset):
    def __init__(self, data_list, transform=None):
        """
        Args:
            data_list: list of (img_path, label)
            transform: 数据增强
        """
        self.data_list = data_list
        self.transform = transform

    def __len__(self):
        return len(self.data_list)

    def __getitem__(self, idx):
        img_path, label = self.data_list[idx]

        # 1. 读取数据
        image = Image.open(img_path).convert("RGB")

        # 2. 数据增强
        if self.transform is not None:
            image = self.transform(image)

        # 3. 构造输出
        sample = {
            "image": image,
            "label": label,
            "path": img_path
        }

        return sample
```

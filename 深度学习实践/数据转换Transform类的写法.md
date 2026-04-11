# 深度学习中对数据进行特征提取或者数据增强时用到一个Transform

一般在图像领域中，是包装好的，比如说Crop、翻转、之类的。

但是在其它一些特定场景的领域，需要自定义一些Transform类，进行特征提取、数据增强之类的操作。


Transform操作执行的本质是靠def __call__(self, sample)这个方法，调用Transform类后返回的数据就是 call方法返回的数据。因此要进行的一些数据操作需要再call里实现。

在实际中，如果自己写很多个transform类用的话，应当保持__call__方法接收的参数一样，否则会报错。

因此，可以自定义一个对标签进行增强的类，将标签转成 1 0，例如：

```python
class LabelTransform(object):
    def __init__(self, mapping=None):
        self.mapping = mapping or {
            'P': 1,
            'N': 0,
        }
    def __call__(self, label):
        trans_label = self.mapping[label]
        return trans_label
```

此外，也可以自定义Compse类，传入n个transform，依次对样本应用这些transform

```python

class Compose(object):
    def __init__(self, augs):
        self.augs = augs

    def __call__(self, label):
        for aug in self.augs:
            x = aug(x)
        return x
```

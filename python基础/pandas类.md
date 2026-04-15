数据清洗、转换、分析之类的工作难免也要用到pandas，其中用到的比较多的是csv、json，pandas比原生python操作更方便，并且有对文件读写的优化。

参考菜鸟教程中的说明

https://www.runoob.com/pandas/pandas-tutorial.html#:~:text=%EE%80%80Pan%EE%80%80%EE%80%81das%EE%80%81%20可以从各种文件格式比如%20CSV、JSON、SQL、Microsoft


- Pandas 可以从各种文件格式比如 CSV、JSON、SQL、Microsoft Excel 导入数据
- 数据清洗、数据转换、数据分析、数据可视化（整合 Matplotlib 和 Seaborn 可视化库）。
- Pandas 的主要数据结构是 Series （一维数据，一组索引和数据）与 DataFrame（二维数据，由 Series 组成的字典（共同用一个索引）。
- Pandas的很多操作的思想可以类似为数据库SQL的查表的CRUD操作。
- Pandas提供了向量化的操作，可以一次性对整列数据做运算，不必像python一样。
- 数值计算（加减乘除）、条件筛选、特征工程、列运算可以使用向量化
- Pandas 使用NaN（Not a Number）来表示缺失或无值。
  
  ```python

# 创建一个Series
ser = pd.Series(data = data,name=name,dtype=np.init64)
# 创建一个dataframe
df = pd.DataFrame(dict(list))
df = pd.DataFrame(list(dict))
  ```

merge()	合并多个 DataFrame（类似 SQL 的 JOIN 操作）
concat()	按行或按列连接多个 DataFrame
to_csv()	将 DataFrame 导出为 CSV 文件
to_excel()	将 DataFrame 导出为 Excel 文件
to_json()	将 DataFrame 导出为 JSON 格式
to_sql()	将 DataFrame 导出为 SQL 数据库
query()	使用 SQL 风格的语法查询 DataFrame
CSV（Comma-Separated Values，逗号分隔值，有时也称为字符分隔值，因为分隔字符也可以不是逗号），其文件以纯文本形式存储表格数据（数字和文本）。
CSV 是一种通用的、相对简单的文件格式，被用户、商业和科学广泛应用。


DataFrame.to_excel()	将 DataFrame 写入 Excel 文件
pd.ExcelWriter()	写入多个 DataFrame 到同一 Excel 文件的不同表单

JSON（JavaScript Object Notation，JavaScript 对象表示法），是存储和交换文本信息的语法，类似 XML。
JSON 比 XML 更小、更快，更易解析
JSON可将内嵌数据解析出来，json_normalize()



菜鸟教程里列出来了常用函数，主要关注  读取数据、数据选择和切片、数据分组和聚合、数据选择和过滤，这几个用得比较多
用到数据的排序和聚合可参考看一遍：https://www.runoob.com/pandas/pandas-sorting.html

Pandas相关性分析

```python
# 计算皮尔逊相关系数
correlation = df.corr(method='pearson')
```

可视化相关性: seaborn

相关性分析中的应用

在机器学习建模中，相关性分析常常用于特征选择。通过分析不同特征之间的相关性，可以帮助我们选择与目标变量最相关的特征，并去除与其他特征高度相关的冗余特征，从而提高模型的表现和效率

数据可视化


功能主要通过 DataFrame.plot() 和 Series.plot() 方法实现，这些方法实际上是对 Matplotlib 库的封装，简化了图表的绘制过程。
https://www.runoob.com/pandas/pandas-matplotlib.html


# 实际中可以用到的性能优化

https://www.runoob.com/pandas/pandas-optimization.html
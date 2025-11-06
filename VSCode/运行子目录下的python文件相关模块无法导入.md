---
UID: 20251105134329
tags: 
created: 2025-11-05
---
### 报错
找不到某子文件夹下的某模块
### 出现问题的原因
VSCode中pylance运行python，没有把子目录加入到环境变量
### 解决办法
在项目根目录新建一个 dev.env 文件，把字母路加入到PATH中
```
PYTHONPATH=./generate_results_report:./utils:${PYTHONPATH}
```

在.vscode文件夹下的settings.json中，添加一行
```
"python.envFile": "${workspaceFolder}/dev.env"
```



---
UID: 20251105134329
tags: 
created: 2025-11-05
---
### 报错
找不到某子文件夹下的某模块

### 解决办法
在  vscode/settings.json  加入
```
"terminal.integrated.env.windows": {

"PYTHONPATH": "${workspaceFolder}"

},

"terminal.integrated.env.osx": {

"PYTHONPATH": "${workspaceFolder}"

},

"terminal.integrated.env.linux": {

"PYTHONPATH": "${workspaceFolder}"

}


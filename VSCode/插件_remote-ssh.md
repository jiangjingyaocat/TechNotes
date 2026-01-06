---
UID: 20251105135045
tags: 
created: 2025-11-05
---
## INTRODUCTION
远程连接的插件
实时修改远程代码，进行调试
## 配置密钥登录，避免每次打开项目都要输入密码
首先生成密钥
公钥（id_rsa_myusername.pub）：上传到远程服务器的 ~/.ssh/authorized_keys 文件里，用于允许你用对应私钥登录
点remote-ssh的图标，点设置齿轮，点击上方下拉框中第一个文件，按照以下配置，在下边配置中填私钥位置
```
Host myusername

	HostName IPAdress
	
	User myusername
	
	IdentityFile ~/.ssh/id_rsa_myusername
	
	StrictHostKeyChecking no
```



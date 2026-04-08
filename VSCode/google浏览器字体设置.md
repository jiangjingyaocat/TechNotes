---
UID: 20260408211822
tags: 
created: 2026-04-08
---
## 设置了 Cochin  和 隶变

step1 : 在google浏览器 设置->外观->字体设置中更改字体设置

仅仅step1不足以将所有页面的字体都改成想要的，所以需要用插件再设置全局字体

step2: 使用插件 Stylus

```json
/* =========================
   1. 全局强制字体覆盖
   OpenDyslexic  阅读障碍字体，电脑上适配不是很好。
   ========================= */
* {
    font-family:"Cochin","OpenDyslexic", "Big Caslon","Domaine Display","Georgia","Palatino", sans-serif !important;
}
/* =========================
   3. 代码块保护
   ========================= */
code, pre, kbd, samp, tt {
    font-family: "SFMono-Regular", "Menlo", "Consolas", monospace !important;
} 

/* =========================
   4. 防止 UI 组件污染
   ========================= */
button, input, textarea, select {
    font-family: inherit !important;
}

/* =========================
   5. 修复 GitHub / 现代网站
   ========================= */
[class*="font"],
[class*="Font"],
[class*="text"] {
    font-family: inherit !important;
}

/* 中文 */
:lang(zh),
[lang="zh"],
[lang*="zh"] {
    letter-spacing: 0.1px;
}

/* 英文 *05*/
:lang(en),
[lang="en"],
[lang*="en"] {
    letter-spacing: 0.1px;
    word-spacing: 0.2px;
}

```





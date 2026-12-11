# 余温 Ember · UI 组件与动画规范

## 1. 窑火之灵角色组件

- **位置**：页面左上角，位于对话框左上方。
- **动画**：上下悬浮浮动循环。
  - 垂直方向小幅度位移；
  - 速度舒缓，无旋转，不剧烈抖动；
  - 持续无限循环，页面打开即播放；
  - **不受打字动画影响**（独立于对话文本的打字效果，始终按自身节奏浮动）。
- **参数参考**：Y 轴 ±8px，周期 3s，`ease-in-out` 往复浮动。

参考实现：

```css
@keyframes yhzl-float {
  0%, 100% { transform: translateY(-8px); }
  50%      { transform: translateY(8px); }
}

.yhzl {
  animation: yhzl-float 3s ease-in-out infinite;
}

/* 若用户系统开启「减少动态效果」，可降级为静止 */
@media (prefers-reduced-motion: reduce) {
  .yhzl { animation: none; }
}
```

```html
<img class="yhzl" src="assets/yhzl-idle.png" alt="窑火之灵">
```

## 2. 对话文本框组件（打字机）

- **位置**：窑火之灵角色右侧。
- **动画**：逐字快速打字输出，渲染完整文本。

参考实现：

```js
/**
 * 打字机效果：逐字输出完整文本
 * @param {HTMLElement} el   文本容器
 * @param {string} text      要渲染的完整文本
 * @param {number} speed     每个字的间隔（ms），"快速"建议 20–35
 * @returns {number}         interval id，可用于跳过动画
 */
function typeText(el, text, speed = 28) {
  el.textContent = "";
  let i = 0;
  const timer = setInterval(() => {
    el.textContent += text[i++];
    if (i >= text.length) clearInterval(timer);
  }, speed);
  return timer;
}
```

```html
<div class="dialog">
  <img class="yhzl" src="assets/yhzl-idle.png" alt="窑火之灵">
  <div class="dialog-box">
    <p id="dialog-text"></p>
  </div>
</div>
```

```js
typeText(document.getElementById('dialog-text'), '欢迎来到余温 Ember，窑火在此为你点亮。');
```

布局示意：

```
┌─────────────────────────────────────┐
│ [窑火之灵]   ┌───────────────────┐   │
│  (悬浮中)    │  对话文本逐字输出…  │   │
│             └───────────────────┘   │
└─────────────────────────────────────┘
```

要点：

- 角色与对话框左右并排，角色在左、文本在右；
- 角色的浮动动画与文本打字动画互相独立，互不阻塞；
- 打字输出完毕后保留完整文本，不清屏。

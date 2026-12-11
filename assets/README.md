# Assets 资源清单

## 窑火之灵（YHZL）表情立绘

「窑火之灵」是余温 Ember 游戏中的角色/吉祥物形象，目前有三种情绪状态的 PNG 立绘：

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `yhzl-idle.png` | 正常 / 待机 | 窑火之灵的默认形象 |
| `yhzl-happy.png` | 开心 | 玩家做出正确选择、获得正向反馈时使用 |
| `yhzl-sad.png` | 难过 | 玩家掉血 / 选错 / 受挫时使用 |

规格：均为 **1536 × 1536** 像素，**PNG（RGBA，带透明背景）**，单张约 700–760 KB。

### 在 HTML 中的用法

可以直接插入，PNG（含透明通道）浏览器原生支持：

```html
<!-- 相对路径引用（相对于当前 HTML 文件） -->
<img src="assets/yhzl-idle.png" alt="窑火之灵" width="120" height="120">

<!-- 按状态切换 -->
<img id="yhzl" src="assets/yhzl-idle.png" alt="窑火之灵">

<script>
  const yhzl = document.getElementById('yhzl');
  // happy → 开心，sad → 难过，idle → 正常
  function setYhzlMood(mood) {
    yhzl.src = `assets/yhzl-${mood}.png`;
  }
</script>
```

也可以用 CSS 背景图：

```css
.yhzl {
  width: 120px;
  height: 120px;
  background: url("assets/yhzl-idle.png") center / contain no-repeat;
}
```

注意事项：

- 路径必须相对于 HTML 文件位置正确（本项目 HTML 在根目录，图片在 `assets/` 下，所以是 `assets/xxx.png`）。
- 图片是 1536×1536 的大图，只用于小尺寸显示时建议用 `width`/`height` 控制尺寸，或提前压缩/缩放，避免加载浪费。
- 透明背景在浏览器中正常生效，可叠加在页面背景上。

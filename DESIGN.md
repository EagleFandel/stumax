# Design System - Stumax 上海高考英语 OS

## Product Context

- **What this is:** 一个证据分层、可执行、可记录、可撤回的上海高考英语学习工作台。网页是现有 Markdown、JSON 和训练数据契约的可读投影，不是第二套内容系统。
- **Who it is for:** 希望停止凭感觉做题、需要明确下一步动作的上海高中生。
- **Space:** 长文知识工具、训练工作台、证据索引。
- **Project type:** 响应式静态 Web 应用，带浏览器本地训练记录与离线阅读。
- **Memorable thing:** 像一本有页边批注的专业训练手册，安静、可信，而且总能告诉学生下一步做什么。

## Approved Direction

- **Aesthetic:** 编辑式手册。
- **Typography:** A2 按内容职责分工。
- **Desktop layout:** L1 书架导航、正文书页、页边批注。
- **Mobile layout:** M1 顶部上下文、单栏正文、底部主导航。
- **Color:** C1 青墨纸白。
- **Decoration:** Minimal。依靠字体、细分隔线、页边批注和留白建立层次。
- **Motion:** Minimal functional。只为状态变化、抽屉和焦点移动服务。

## Typography

### Families

- **Chapter headings and explanatory prose:** Noto Serif SC Variable。
- **Navigation, SOP actions, forms, labels and controls:** Noto Sans SC Variable。
- **Rule IDs, source IDs and compact metadata:** IBM Plex Mono or a metric-compatible local monospace fallback。
- **Loading:** Self-host variable fonts. Do not depend on Google Fonts. Load only required weights and use `font-display: swap`.

### Scale

| Role | Size | Line height | Family |
|---|---:|---:|---|
| Display | 36px | 1.35 | Serif |
| Page title | 28px | 1.42 | Serif |
| Section title | 20px | 1.45 | Serif |
| Reading body | 17px | 1.82 | Serif |
| SOP action | 16px | 1.70 | Sans |
| UI body | 14px | 1.65 | Sans |
| Labels | 12px | 1.55 | Sans |
| IDs and metadata | 11-12px | 1.50 | Mono |

Rules:

- Letter spacing is always `0` for Chinese prose and UI text.
- Do not scale font size with viewport width. Change layout at breakpoints instead.
- Reading lines must stay near 32-40 Chinese characters and never exceed a `42rem` content width.
- Explanations use serif; commands and current actions use sans. Do not mix families decoratively.
- Buttons and compact controls must keep labels on one or two intentional lines without clipping.

## Color

### Core Tokens

```css
:root {
  --canvas: #f1f4f3;
  --surface: #fcfdfc;
  --surface-subtle: #f5f7f6;
  --line: #d9dfdd;
  --ink: #182321;
  --muted: #65716d;
  --identity: #173c3a;
  --action: #0b6b65;
  --provisional: #a15c00;
  --provisional-bg: #fff2d8;
  --research: #2f5d8a;
  --conflict: #8a3741;
  --validated: #2f6b42;
  --focus: #0b6b65;
}
```

### Semantic Rules

- `identity` is for the main navigation and product identity, not every heading.
- `action` is for current navigation, primary commands and focus rings.
- `provisional` means temporary, unconfirmed or requiring care.
- `research` means general research evidence, not official Shanghai validation.
- `conflict` means conflict, withdrawal, destructive action or failed contract.
- `validated` is reserved for a future real `VALIDATED-SH` state. Never use it for `AVAILABLE`.
- Every semantic color is paired with visible text. Color alone never communicates status.
- Main reading surfaces remain cool white and near-black. Avoid a one-note green interface.

### Dark Mode

No automatic dark-mode inversion in the initial release. The approved system is light-first. A future dark theme requires separate contrast, semantic-color and long-reading validation.

## Spacing

- **Base unit:** 4px.
- **Scale:** 4, 8, 12, 16, 24, 32, 48, 64px.
- **Reading density:** Comfortable. Paragraph rhythm and section gaps are more important than card padding.
- **Desktop page padding:** 32-48px around the main reading region.
- **Mobile page padding:** 16px.
- **Touch targets:** At least 44px, normally 48px.
- **Paragraph spacing:** 0.9-1.1em according to content type.
- **Section spacing:** 32-48px for full sections; 16-24px inside an SOP stage.

## Layout

### Desktop L1

- Left bookcase navigation: approximately 14rem.
- Main reading page: maximum 42rem.
- Right context rail: approximately 15rem.
- The trust strip spans the full viewport above all three columns.
- The main page is unframed. Do not place the article inside a decorative card.
- The right rail contains page navigation and evidence context, not unrelated widgets.

### Responsive Collapse

- Wide desktop: left navigation + reading page + right rail.
- Laptop/tablet: right rail becomes a drawer; left navigation remains.
- Narrow tablet: left navigation also becomes a drawer.
- Mobile: single reading column, compact trust strip, contextual top bar and bottom navigation.

### Mobile M1

- Top bar: `目录 / 当前章节 / 证据`.
- Bottom navigation: `开始 / 模块 / 训练 / 复盘`.
- Exam and evidence indexes remain available through the top-level menu.
- Drawers open from the bottom, preserve focus, and never cover the active field without scroll compensation.
- The bottom navigation reserves the device safe area and never overlaps content.

## Component Rules

### Global Trust Strip

- Every deep-linked page shows release, target year, baseline year and system identity.
- The strip may collapse to one compact line but cannot be permanently dismissed.
- Any exam number repeats its year/status locally so screenshots retain context.

### Navigation

- Navigation is text-first and task-oriented: Start, Modules, Practice, Review, Exam, Evidence.
- Module pages always expose Map, SOP, Quick Reference and Training Loop.
- Current state uses background plus text weight, not color alone.

### Article and SOP

- Explanatory prose flows continuously without card fragmentation.
- SOP stages use number, trigger/action title, stop condition and fallback.
- Rule IDs link to a full rule page and can open a contextual evidence drawer.
- Quick mode hides long explanations but never hides rule status or fallback.

### Evidence UI

- Keep four independent dimensions visible: content completeness, rule maturity, evidence type and answer authority.
- `AVAILABLE` is displayed as `内容可用`, never as a green certification.
- Evidence detail includes applies, does not apply, fallback, failure modes, sources, counterexample search and validation IDs.

### Forms

- Labels remain visible above fields; placeholders never replace labels.
- Inputs and selects use 4px radius, 1px border and at least 44px height.
- Use checkboxes/toggles for binary state, segmented controls for modes and menus for option sets.
- Use Lucide icons for icon commands. Unfamiliar icons require tooltips and accessible names.
- First answers are immutable; corrections are visually separate revisions.

### Cards and Surfaces

- Cards are limited to repeated items, dialogs and genuinely framed tools.
- No cards inside cards and no dashboard card wall.
- Page sections are unframed bands separated by whitespace or thin rules.
- Radius scale is 3px for compact controls and 6px for dialogs/drawers. No pill-shaped text controls except tags with real categorical meaning.

## Motion

- Micro feedback: 120ms.
- Navigation and disclosure: 150ms.
- Drawer and modal: 180ms.
- Enter uses ease-out; exit uses ease-in; movement uses ease-in-out.
- No decorative entrance choreography, scroll animation or celebration effects.
- Respect `prefers-reduced-motion`; reduced mode removes transforms and uses immediate opacity/state changes.

## Accessibility

- Target WCAG 2.2 AA.
- Provide skip links, landmarks, semantic headings and visible keyboard focus.
- Drawer/modal focus is trapped and returned to the trigger on close.
- Status and validation changes have appropriate live-region behavior without repeated announcements.
- Long tables convert to grouped rows or definition lists on narrow screens; critical boundaries cannot hide behind horizontal scroll.
- Page zoom at 200% must not overlap navigation, status text or fixed controls.
- Print styles preserve status, source IDs and fallbacks while removing interactive chrome.

## Decisions Log

| Date | Decision | Rationale |
|---|---|---|
| 2026-07-29 | Static local-first learning workspace | Improves reading and execution without adding accounts, cloud state or authority drift |
| 2026-07-29 | A editorial-manual aesthetic | User approved continuous reading and professional handbook character |
| 2026-07-29 | A2 role-based typography | Serif explanations and sans actions make reading and execution distinguishable |
| 2026-07-29 | L1 desktop layout | Keeps global location, article and evidence context visible together |
| 2026-07-29 | M1 mobile layout | Reassigns desktop rails to top context and thumb-reachable bottom navigation |
| 2026-07-29 | C1 ink-green palette | Provides a distinct identity while keeping provisional, research and conflict states separate |

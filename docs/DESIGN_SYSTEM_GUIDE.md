# Enterprise SaaS Design System Guide

This document defines the design tokens, CSS variables, typography rules, component patterns, and micro-animation specifications for the framework frontend.

---

## 1. Design System Tokens & Variables

```css
:root {
    --bg-primary: #090D16;
    --bg-secondary: #0F172A;
    --bg-card: rgba(30, 41, 59, 0.7);
    --bg-glass: rgba(15, 23, 42, 0.75);

    --border-glass: rgba(255, 255, 255, 0.08);
    --border-highlight: rgba(0, 229, 255, 0.3);

    --text-primary: #F8FAFC;
    --text-secondary: #94A3B8;
    --text-muted: #64748B;

    --accent-cyan: #00E5FF;
    --accent-emerald: #10B981;
    --accent-indigo: #6366F1;
    --accent-amber: #F59E0B;
    --accent-rose: #F43F5E;
}
```

---

## 2. Typography Rules

- **Primary Font**: `Inter` (Weights: 400, 500, 600, 700, 800)
- **Monospace Font**: `JetBrains Mono` (For Workflow IDs, Evidence Citations, JSON Payloads)
- **Headings**:
  - H1: 28px / 800 Weight / `#F3F4F6`
  - H2: 22px / 700 Weight / `#F3F4F6`
  - H3: 18px / 700 Weight / `#F3F4F6`

---

## 3. UI Component Specifications

### Glassmorphism Card Pattern
```css
.glass-card {
    background: rgba(15, 23, 42, 0.75);
    backdrop-filter: blur(16px);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 20px;
}
```

### Glowing Status Badges
- `COMPLETED`: Emerald background `rgba(16,185,129,0.15)` with border `#10B981`.
- `RUNNING`: Cyan background `rgba(0,229,255,0.15)` with border `#00E5FF`.
- `PENDING`: Muted background `rgba(148,163,184,0.15)` with border `#94A3B8`.
- `FAILED`: Rose background `rgba(244,63,94,0.15)` with border `#F43F5E`.

# Animation & Interaction Design Guide

This guide defines the animation system, transition curves, CSS keyframes, and micro-interaction principles used across the Streamlit frontend.

---

## 1. CSS Keyframe Animations

```css
/* Shimmer Skeleton Animation */
@keyframes shimmer {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
}

/* Pulse Glow Animation */
@keyframes pulseGlow {
    0% { box-shadow: 0 0 10px rgba(0, 229, 255, 0.2); }
    50% { box-shadow: 0 0 25px rgba(0, 229, 255, 0.6); }
    100% { box-shadow: 0 0 10px rgba(0, 229, 255, 0.2); }
}
```

---

## 2. Transition Easing Curves

- **Card Elevation**: `transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);`
- **Button Hover & Click**: `transition: all 0.25s ease;`
- **Badge Status Glow**: `transition: background-color 0.3s ease, border-color 0.3s ease;`

---

## 3. Micro-Interaction Rules

1. **Subtle Elevation**: Hovering over glassmorphism cards lifts the card by 2px (`transform: translateY(-2px)`).
2. **Glow Accent**: Active elements project colored glow shadows tailored to their agent domain (Cyan for Analytics, Emerald for Data Quality, Indigo for Fusion, Amber for CEO Agent).

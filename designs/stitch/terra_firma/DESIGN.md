# Design System Document: The Grounded Editorial

## 1. Overview & Creative North Star
**Creative North Star: "The Digital Agronomist"**
This design system moves away from the "tech-startup" aesthetic and toward a high-end, editorial experience that feels as reliable as the earth itself. We are building a "Digital Agronomist"—a persona that is authoritative yet accessible, sophisticated yet grounded. 

To achieve this, we reject the rigid, boxed-in layouts of standard dashboards. Instead, we use **Intentional Asymmetry** and **Tonal Depth**. Elements should feel like they are laid out on a physical desk—stacked, layered, and organized with purpose. We prioritize white space (`spacing-12` and `spacing-16`) to allow complex agricultural data to breathe, ensuring that whether a farmer is reading in English or Kiswahili, the information feels curated, not cluttered.

---

## 2. Colors: The Tonal Landscape
Our palette is rooted in the lifecycle of a crop. We use deep, authoritative greens for stability and vibrant sprouts for action.

### The "No-Line" Rule
**Borders are forbidden for sectioning.** To define boundaries between a weather widget and a crop advisory card, do not use a 1px line. Instead, use a background shift. 
*   *Example:* Place a `surface-container-low` (#f3f4f5) card directly onto a `surface` (#f8f9fa) background. The subtle shift in hex value is enough for the eye to perceive a boundary without the "visual noise" of a stroke.

### Surface Hierarchy & Nesting
Treat the UI as a series of nested physical layers. 
1.  **Base Layer:** `surface` (#f8f9fa)
2.  **Sectional Layer:** `surface-container-low` (#f3f4f5) for large groupings.
3.  **Content Layer:** `surface-container-lowest` (#ffffff) for the primary cards containing data.
4.  **Floating Layer:** `surface-bright` for high-priority interactive elements.

### The "Glass & Gradient" Rule
To avoid a flat, "template" look, use **Glassmorphism** for floating navigation or mobile bottom sheets. Use the `surface` color at 80% opacity with a `backdrop-blur` of 12px. 
*   **Signature Texture:** Use a subtle linear gradient from `primary` (#002d1c) to `primary-container` (#00452e) for hero sections and primary CTAs. This creates a "velvet" depth that feels premium and intentional.

---

## 3. Typography: Linguistic Clarity
We use a dual-font system to balance modern authority with high-utility legibility.

*   **Display & Headlines (Manrope):** A geometric sans-serif that feels modern and professional. Use `display-lg` (3.5rem) for high-impact hero statements. In Kiswahili, where words can be longer, ensure `line-height` is set to 1.2 to avoid crowding.
*   **Body & Labels (Public Sans):** Chosen for its exceptional legibility at small sizes. This is critical for technical advisory text.
*   **Editorial Scale:** Use high contrast between `headline-lg` and `body-md`. This "Editorial Scale" guides the farmer's eye immediately to the most critical data point (e.g., "Mvua Inatarajiwa") before they dive into the supporting text.

---

## 4. Elevation & Depth
In this system, elevation is conveyed through **Tonal Layering** rather than heavy drop shadows.

*   **The Layering Principle:** Depth is "stacked." A card (`surface-container-lowest`) sits on a section (`surface-container-low`), which sits on a page (`surface`). This creates a soft, natural lift.
*   **Ambient Shadows:** If an element must float (like a FAB or a Modal), use an extra-diffused shadow: `offset: 0 8px`, `blur: 24px`, `color: rgba(25, 28, 29, 0.06)`. Note the use of the `on-surface` color (#191c1d) for the shadow tint—never use pure black.
*   **The "Ghost Border" Fallback:** For input fields where a boundary is required for accessibility, use the `outline-variant` (#c1c8c2) at **20% opacity**. It should be a whisper of a line, not a shout.

---

## 5. Components

### Cards & Lists
*   **Rule:** Forbid the use of divider lines. 
*   **Implementation:** Use `spacing-4` (1rem) or `spacing-6` (1.5rem) of vertical white space to separate list items. For cards, use a `roundedness-xl` (0.75rem) to soften the "industrial" feel, making the platform feel more approachable and "organic."

### Buttons
*   **Primary:** A gradient from `primary` to `primary-container`. High-contrast `on-primary` (#ffffff) text. Use `rounded-full` for a modern, tactile feel.
*   **Secondary:** `secondary-container` (#8bfe32) background with `on-secondary-container` (#367200) text. This "sprout green" is reserved for growth-oriented actions (e.g., "Add Crop").

### Inputs & Selects
*   **Style:** Minimalist. No heavy borders. Use `surface-container-high` as the background for the input field with a `rounded-md` (0.375rem) corner.
*   **States:** On focus, transition the background to `surface-container-highest` and add a "Ghost Border" using the `primary` color at 30% opacity.

### Weather & Crop Chips
*   **Style:** Use a combination of `tertiary-fixed` (#ffdcc5) for earth-based data (soil health, harvest) and `primary-fixed` (#b1f0ce) for growth-based data (weather, irrigation).
*   **Iconography:** Use "Duotone" icons where the secondary path is set to 30% opacity. This adds a level of custom detail found in bespoke editorial sites.

---

## 6. Do's and Don'ts

### Do
*   **Do** use asymmetrical layouts. A 2/3 width card next to a 1/3 width card creates more visual interest than two equal boxes.
*   **Do** prioritize Kiswahili legibility. Always test "Display" type with long words like *"Ushauri wa Kilimo."*
*   **Do** use `surface-dim` for "inactive" or "past" data states to push them into the background.

### Don't
*   **Don't** use 1px solid black or grey borders. This instantly kills the "High-End Editorial" feel.
*   **Don't** use standard Material Design "Elevations" (1dp, 2dp). Stick to our Tonal Layering.
*   **Don't** crowd the edges. If a component is near the edge of the screen, give it at least `spacing-8` (2rem) of "breathing room."

---

## 7. Signature Elements: The "Soil & Sprout" Accent
To ground the digital experience in the local context, use `tertiary` (#3e1e03) sparingly as an accent for "earth" elements (e.g., soil pH levels, tilling dates). This warm brown acts as an anchor against the cool greens, reminding the user that this platform is built for the dirt under their fingernails, not just the pixels on their screen.
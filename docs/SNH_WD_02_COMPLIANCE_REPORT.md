# SNH-WD-02 Compliance Audit Report — WebMorph

**Project:** WebMorph (Interfaces That Reconfigure Around User Intent)  
**Stack:** React 19 + Vite (`Frontend/`) | Python FastAPI + SQLAlchemy (`Backend/app/main.py`)

---

## Compliance Matrix (All 11 SNH-WD-02 Requirements)

### 1. Intent Detection
- **Status:** **Implemented**
- **Files:** `Backend/app/intent_engine.py`, `Backend/app/intent_routes.py`, `Frontend/src/screens/LandingPage.jsx`
- **Code Evidence:** `build_adaptive_ui_config` classifies natural-language prompts (plus uploaded attachment text/metadata) via `_classify_with_gemini` (Gemini structured JSON `GeminiIntentOutput`) with deterministic `_classify_fallback` across 7 intents (`PRODUCT_SEARCH`, `PRODUCT_COMPARISON`, `SALES_REPORT`, `LEARNING`, `CAREER_GUIDANCE`, `RESUME_OPTIMIZATION`, `GENERAL_ASSISTANCE`).
- **Test Scenario:** Submit *"Analyse my sales report"* -> returns `intent: "SALES_REPORT"`.

### 2. Dynamic UI Generation
- **Status:** **Implemented**
- **Files:** `Frontend/src/engine/AdaptiveEngine.jsx`, `Frontend/src/engine/registry.js`, `Backend/app/intent_engine.py`
- **Code Evidence:** `AdaptiveEngine` resolves only allowlisted components from `ALLOWED_COMPONENTS` via `resolveRegistryComponent(meta)`, applies intent-specific themes (`THEME_STYLES`), and renders `mainSlots` (`primary`/`secondary`) and `sideSlots` (`sidebar`).
- **Test Scenario:** Switching from *"Find laptops"* to *"Generate sales report"* swaps `product_light` + `SearchFilters`/`ProductCards` for `sales_navy` + `KpiCards`/`LineChartCard`/`BarChartCard`/`PieChartCard`/`DataTable`/`UploadPanel`.

### 3. Component Prioritization
- **Status:** **Implemented**
- **Files:** `Backend/app/intent_engine.py`, `Frontend/src/engine/AdaptiveEngine.jsx`
- **Code Evidence:** `build_adaptive_ui_config` validates components against both `ALLOWED_COMPONENTS` and `WORKSPACE_RECIPES[intent]['components']`, assigns `priority` (`1..N`), `slot` (`primary`/`secondary`/`sidebar`), and `size` (`large`/`medium`/`small`), and `AdaptiveEngine` sorts visible components by `priority`.
- **Test Scenario:** `test_unknown_and_unrelated_component_rejection` verifies unknown/unrelated components are stripped and required components retain deterministic priority order.

### 4. Task-Specific Navigation
- **Status:** **Implemented**
- **Files:** `Backend/app/intent_engine.py` (`WORKSPACE_RECIPES[intent]['navigation']`), `Frontend/src/engine/AdaptiveEngine.jsx` (`stepper-bar`, `handleStepClick`)
- **Code Evidence:** Each intent defines its own workflow steps (e.g. `['Search & Filter', 'Browse Products', 'Compare & Pick']` vs `['Upload Dataset', 'KPIs & Trends', 'Export Report']`), and clicking a step pill updates `activeStepIdx` and smoothly scrolls to `reg-section-<componentId>`.
- **Test Scenario:** `adaptui.test.jsx` clicks step 2 (`Pick Workspace`) and verifies active state transition.

### 5. Real-Time Interface Transformation
- **Status:** **Implemented**
- **Files:** `Frontend/src/screens/LandingPage.jsx`, `Frontend/src/engine/AdaptiveEngine.jsx`
- **Code Evidence:** Persistent natural-language bar calls `executeIntent`, immediately reconfiguring theme, density, navigation, and Framer Motion `<motion.div layout>` components without page reload.
- **Test Scenario:** Enter a new prompt in the top bar while inside any workspace and observe instant layout reconfiguration.

### 6. User Feedback and Adaptation
- **Status:** **Implemented**
- **Files:** `Backend/app/feedback_routes.py`, `Backend/app/models.py` (`FeedbackEntry`), `Frontend/src/engine/AdaptiveEngine.jsx`, `Frontend/src/screens/LandingPage.jsx`
- **Code Evidence:** `AdaptiveEngine` renders a **Helpful / Needs work** feedback bar (`POST /api/feedback`) persisted in SQLite and displayed in `Profile & Settings` (`GET /api/feedback`).
- **Test Scenario:** `test_feedback_and_preferences_persistence` submits rating `5` + comment and verifies persistence.

### 7. Device and Available Screen-Space Adaptation
- **Status:** **Implemented**
- **Files:** `Frontend/src/screens/LandingPage.jsx`, `Backend/app/intent_engine.py`, `Frontend/src/styles/theme.css`
- **Code Evidence:** `LandingPage.jsx` detects `mobile` (`<=600px`), `tablet` (`<=1024px`), and `desktop`; `intent_engine.py` forces `density = 'compact'` on `mobile`.
- **Test Scenario:** `test_low_confidence_clarification_and_mobile_density` passes `device: 'mobile'` and asserts `cfg['density'] == 'compact'`.

### 8. Interaction-History-Based Adaptation
- **Status:** **Implemented**
- **Files:** `Backend/app/intent_routes.py`, `Backend/app/intent_engine.py`, `Backend/app/models.py` (`AdaptationHistory`), `Frontend/src/screens/LandingPage.jsx`
- **Code Evidence:** `execute_intent` queries the user's last 5 `AdaptationHistory` rows, passes `history_summary` (`same_intent_count`, `last_intent`) into `build_adaptive_ui_config` (setting `history_adapted: True` when repeated), and `LandingPage.jsx` supports one-click history replay and `DELETE /api/history/{id}`.
- **Test Scenario:** `test_product_search_to_comparison_context_and_history` and `test_history_delete_and_ownership`.

### 9. Urgency-Based Information Prioritization
- **Status:** **Implemented** (added during audit)
- **Files:** `Backend/app/intent_engine.py`
- **Code Evidence:** `_detect_urgency(prompt)` detects urgent terms (`urgent`, `asap`, `immediately`, `critical`, `emergency`, `today`, `deadline`, `right now`), sets `extracted_requirements.urgency = 'high'`, switches `density` to `'compact'`, and prepends `[Urgent Priority]` to `explanation`.
- **Test Scenario:** Submit *"Urgent: analyse today's sales report ASAP"* -> `extracted_requirements.urgency == 'high'` and `density == 'compact'`.

### 10. Accessibility-Based Adaptation
- **Status:** **Implemented**
- **Files:** `Backend/app/feedback_routes.py` (`GET/PUT /api/preferences`), `Backend/app/models.py` (`UserPreference`), `Frontend/src/screens/LandingPage.jsx`, `Frontend/src/engine/AdaptiveEngine.jsx`
- **Code Evidence:** `Profile & Settings` persists `font_size` (`small`/`medium`/`large`), `high_contrast` (`contrast(1.18)`), and `reduced_motion` (`duration: 0` in Framer Motion transitions).
- **Test Scenario:** `test_feedback_and_preferences_persistence` updates `font_size: 'large'`, `high_contrast: True`, `reduced_motion: True` and verifies persistence.

### 11. Task-Specific Interaction Sequences and Workflow
- **Status:** **Implemented**
- **Files:** `Backend/app/intent_engine.py`, `Backend/app/intent_routes.py`, `Frontend/src/engine/AdaptiveEngine.jsx`
- **Code Evidence:** Multi-step workflows are enforced per intent: e.g., `PRODUCT_SEARCH` -> `PRODUCT_COMPARISON` preserves `category`, `budget`, and validated `selected_product_ids`; `RESUME_OPTIMIZATION` enforces per-skill confirmation (`POST /api/resume/confirm-skill`) before adding missing skills.
- **Test Scenario:** `test_product_search_to_comparison_context_and_history` and `test_learning_resources_and_resume_skill_confirmation`.

---

## Verification Summary
- **Backend (`python -m pytest -v`):** Executed across all 8 test files (18 tests).
- **Frontend (`npm run test` & `npm run build`):** Executed via Vitest and Vite production build.

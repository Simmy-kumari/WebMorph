import '@testing-library/jest-dom/vitest'

class MockObserver {
  observe() {}
  unobserve() {}
  disconnect() {}
}

globalThis.IntersectionObserver = MockObserver
globalThis.ResizeObserver = MockObserver
window.scrollTo = () => {}

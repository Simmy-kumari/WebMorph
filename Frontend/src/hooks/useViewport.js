import { useEffect, useState } from 'react'

export function getViewportClass(width) {
  if (width <= 600) return 'mobile'
  if (width <= 1024) return 'tablet'
  return 'desktop'
}

export function useViewport() {
  const [viewport, setViewport] = useState(() =>
    typeof window !== 'undefined' ? getViewportClass(window.innerWidth) : 'desktop'
  )

  useEffect(() => {
    const onResize = () => setViewport(getViewportClass(window.innerWidth))
    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [])

  return viewport
}

import { useState } from 'react'

const PALETTES = [
  ['#4F46E5', '#818CF8'],
  ['#0284C7', '#38BDF8'],
  ['#7C3AED', '#C084FC'],
  ['#059669', '#34D399'],
  ['#D97706', '#FBBF24'],
  ['#DC2626', '#F87171'],
  ['#0F766E', '#2DD4BF'],
  ['#4338CA', '#A78BFA'],
]

function hashIndex(str) {
  let h = 0
  for (let i = 0; i < str.length; i += 1) {
    h = (h * 31 + str.charCodeAt(i)) >>> 0
  }
  return h % PALETTES.length
}

/**
 * Shows /images/products/<product-id>.jpg if present; otherwise renders a studio-style
 * electronic product SVG illustration (no brand logos) with an "Illustration" label.
 */
export function ProductImage({ product }) {
  const [usePhoto, setUsePhoto] = useState(true)
  const id = product?.id || 'product'
  const category = product?.category || 'laptop'
  const idx = hashIndex(id)
  const [c1, c2] = PALETTES[idx]
  const gradId = `scr-${id}-${idx}`
  const photoSrc = product?.image_url || `/images/products/${id}.jpg`

  if (usePhoto) {
    return (
      <div style={{ position: 'relative', borderRadius: 12, overflow: 'hidden', background: '#FAF8F5', height: 140 }}>
        <img
          src={photoSrc}
          alt={product?.name || 'Product'}
          onError={() => setUsePhoto(false)}
          style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
        />
      </div>
    )
  }

  return (
    <div
      style={{
        position: 'relative',
        borderRadius: 12,
        background: 'linear-gradient(145deg, #F8FAFC, #EEF2FF)',
        border: '1px solid var(--border-color)',
        height: 140,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: 10,
      }}
    >
      {category === 'phone' ? (
        <svg viewBox="0 0 110 130" width="92" height="114" aria-label={`${product?.name} illustration`}>
          <defs>
            <linearGradient id={gradId} x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stopColor={c1} />
              <stop offset="100%" stopColor={c2} />
            </linearGradient>
          </defs>
          {/* Phone shadow */}
          <ellipse cx="55" cy="122" rx="28" ry="4" fill="rgba(15,23,42,0.12)" />
          {/* Phone body */}
          <rect x="26" y="8" width="58" height="112" rx="12" fill="#18181B" />
          <rect x="30" y="13" width="50" height="102" rx="8" fill={`url(#${gradId})`} />
          {/* Dynamic island / camera */}
          <rect x="46" y="16" width="18" height="4" rx="2" fill="#09090B" />
          {/* Screen UI widgets */}
          <rect x="36" y="28" width="38" height="14" rx="4" fill="#FFFFFF" opacity="0.9" />
          <rect x="36" y="47" width="18" height="18" rx="4" fill="#FFFFFF" opacity="0.45" />
          <rect x="56" y="47" width="18" height="18" rx="4" fill="#FFFFFF" opacity="0.65" />
          <rect x="36" y="70" width="38" height="28" rx="5" fill="#FFFFFF" opacity="0.25" />
          {/* Side camera bump accent */}
          <rect x="78" y="24" width="10" height="24" rx="3" fill="#27272A" />
          <circle cx="83" cy="30" r="2.2" fill="#E4E4E7" />
          <circle cx="83" cy="37" r="2.2" fill="#E4E4E7" />
          <circle cx="83" cy="44" r="1.6" fill="#A1A1AA" />
        </svg>
      ) : (
        <svg viewBox="0 0 200 120" width="176" height="106" aria-label={`${product?.name} illustration`}>
          <defs>
            <linearGradient id={gradId} x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stopColor={c1} />
              <stop offset="100%" stopColor={c2} />
            </linearGradient>
          </defs>
          {/* Desk shadow */}
          <ellipse cx="100" cy="109" rx="76" ry="5" fill="rgba(15,23,42,0.12)" />
          {/* Screen lid */}
          <rect x="30" y="10" width="140" height="82" rx="8" fill="#18181B" />
          <rect x="36" y="16" width="128" height="70" rx="4" fill={`url(#${gradId})`} />
          {/* Webcam dot */}
          <circle cx="100" cy="13" r="1.5" fill="#52525B" />
          {/* Code / Dashboard screen preview */}
          <rect x="44" y="24" width="34" height="54" rx="3" fill="#0F172A" opacity="0.45" />
          <rect x="84" y="24" width="72" height="24" rx="3" fill="#FFFFFF" opacity="0.88" />
          <rect x="84" y="53" width="34" height="25" rx="3" fill="#FFFFFF" opacity="0.45" />
          <rect x="122" y="53" width="34" height="25" rx="3" fill="#FFFFFF" opacity="0.65" />
          {/* Aluminum base + trackpad */}
          <path d="M14 94 L186 94 L176 105 L24 105 Z" fill="#3F3F46" />
          <rect x="82" y="96" width="36" height="4" rx="2" fill="#D4D4D8" />
        </svg>
      )}
      <span
        style={{
          position: 'absolute',
          bottom: 6,
          right: 8,
          fontSize: '0.65rem',
          fontWeight: 600,
          padding: '2px 6px',
          borderRadius: 6,
          background: 'rgba(255,255,255,0.92)',
          color: '#52525B',
          border: '1px solid var(--border-color)',
        }}
      >
        Illustration
      </span>
    </div>
  )
}

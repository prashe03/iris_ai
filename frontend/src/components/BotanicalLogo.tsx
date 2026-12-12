export function BotanicalLogo({ className = "w-9 h-9" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 64 64"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
    >
      <defs>
        <linearGradient id="irisPetalMain" x1="12" y1="8" x2="52" y2="56" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#8B5CF6" />
          <stop offset="55%" stopColor="#6D28D9" />
          <stop offset="100%" stopColor="#2563EB" />
        </linearGradient>
        <linearGradient id="irisPetalSoft" x1="8" y1="24" x2="56" y2="48" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#DDD6FE" />
          <stop offset="100%" stopColor="#93C5FD" />
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="#F5F3FF" stroke="#DDD6FE" strokeWidth="1.5" />
      {/* Upright standard petal */}
      <path
        d="M32 11C25 18 23 26 32 33C41 26 39 18 32 11Z"
        fill="url(#irisPetalMain)"
      />
      {/* Left fall sepal */}
      <path
        d="M31 32C22 28 13 33 14 42C15 49 25 48 31 38Z"
        fill="url(#irisPetalSoft)"
        stroke="#7C3AED"
        strokeWidth="1.2"
      />
      {/* Right fall sepal */}
      <path
        d="M33 32C42 28 51 33 50 42C49 49 39 48 33 38Z"
        fill="url(#irisPetalSoft)"
        stroke="#4F46E5"
        strokeWidth="1.2"
      />
      {/* Yellow nectar signal */}
      <ellipse cx="32" cy="36" rx="3" ry="4.5" fill="#FACC15" />
      {/* Stem */}
      <path d="M32 40V54" stroke="#4F46E5" strokeWidth="2.2" strokeLinecap="round" />
    </svg>
  );
}

export function BotanicalIllustration({ className = "w-full h-auto" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 360 280"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
    >
      <defs>
        <linearGradient id="heroGradA" x1="80" y1="30" x2="260" y2="230" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#A78BFA" stopOpacity="0.88" />
          <stop offset="55%" stopColor="#7C3AED" stopOpacity="0.92" />
          <stop offset="100%" stopColor="#3B82F6" stopOpacity="0.85" />
        </linearGradient>
        <linearGradient id="heroGradB" x1="40" y1="120" x2="320" y2="250" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#EDE9FE" />
          <stop offset="100%" stopColor="#DBEAFE" />
        </linearGradient>
      </defs>
      <circle cx="180" cy="140" r="115" fill="url(#heroGradB)" />
      <circle cx="180" cy="140" r="95" stroke="#C4B5FD" strokeDasharray="4 6" strokeWidth="1.4" />
      {/* Upright Standards */}
      <path d="M180 38C152 68 148 110 180 138C212 110 208 68 180 38Z" fill="url(#heroGradA)" />
      <path d="M150 62C125 84 128 122 164 136C168 104 166 78 150 62Z" fill="#8B5CF6" fillOpacity="0.7" />
      <path d="M210 62C235 84 232 122 196 136C192 104 194 78 210 62Z" fill="#6366F1" fillOpacity="0.7" />
      {/* Spreading Falls (Sepals) */}
      <path
        d="M174 138C136 126 88 148 92 184C96 218 148 216 174 168Z"
        fill="#DDD6FE"
        stroke="#6D28D9"
        strokeWidth="2"
      />
      <path
        d="M186 138C224 126 272 148 268 184C264 218 212 216 186 168Z"
        fill="#DBEAFE"
        stroke="#4F46E5"
        strokeWidth="2"
      />
      <path
        d="M180 144C158 176 156 226 180 236C204 226 202 176 180 144Z"
        fill="#C4B5FD"
        stroke="#5B21B6"
        strokeWidth="2"
      />
      {/* Signal patches */}
      <ellipse cx="144" cy="166" rx="11" ry="6" transform="rotate(-24 144 166)" fill="#FDE047" />
      <ellipse cx="216" cy="166" rx="11" ry="6" transform="rotate(24 216 166)" fill="#FDE047" />
      <ellipse cx="180" cy="178" rx="7" ry="13" fill="#FACC15" />
      {/* Measurement callout pins */}
      <line x1="78" y1="184" x2="174" y2="184" stroke="#4F46E5" strokeDasharray="3 3" strokeWidth="1.4" />
      <circle cx="78" cy="184" r="4" fill="#4F46E5" />
      <circle cx="180" cy="38" r="4" fill="#7C3AED" />
      <line x1="180" y1="38" x2="275" y2="38" stroke="#7C3AED" strokeDasharray="3 3" strokeWidth="1.4" />
      <text x="280" y="42" fill="#4C1D95" fontSize="11" fontWeight="600" fontFamily="JetBrains Mono">
        Petal
      </text>
      <text x="34" y="188" fill="#3730A3" fontSize="11" fontWeight="600" fontFamily="JetBrains Mono">
        Sepal
      </text>
    </svg>
  );
}

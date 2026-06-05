# Add animations and mobile responsive improvements to globals.css
content = ""

with open("src/app/globals.css", "r", encoding="utf-8-sig") as f:
    content = f.read()

# Add animation keyframes and utility classes
animations = """
/* ============ Page transition animations ============ */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideInRight {
  from {
    opacity: 0;
    transform: translateX(20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

@keyframes slideInLeft {
  from {
    opacity: 0;
    transform: translateX(-20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

@keyframes scaleIn {
  from {
    opacity: 0;
    transform: scale(0.95);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}

/* Animation utility classes */
.animate-fade-in-up {
  animation: fadeInUp 0.4s ease-out;
}

.animate-fade-in {
  animation: fadeIn 0.3s ease-out;
}

.animate-slide-in-right {
  animation: slideInRight 0.3s ease-out;
}

.animate-slide-in-left {
  animation: slideInLeft 0.3s ease-out;
}

.animate-scale-in {
  animation: scaleIn 0.3s ease-out;
}

/* Loading skeleton */
.skeleton {
  background: linear-gradient(90deg, rgba(255,255,255,0.05) 25%, rgba(255,255,255,0.1) 50%, rgba(255,255,255,0.05) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 8px;
}

/* Smooth scroll */
html {
  scroll-behavior: smooth;
}

/* Mobile responsive improvements */
@media (max-width: 640px) {
  /* Stats cards - stack vertically on small screens */
  .stats-grid {
    grid-template-columns: 1fr 1fr !important;
    gap: 0.5rem !important;
  }
  
  /* Order table - horizontal scroll */
  .order-table {
    font-size: 0.75rem !important;
  }
  .order-table td, .order-table th {
    padding: 0.5rem 0.25rem !important;
    white-space: nowrap !important;
  }
  
  /* Chat messages - adjust padding */
  .chat-messages {
    max-height: 50vh !important;
  }
  
  /* Form inputs - full width */
  .form-input {
    padding: 0.625rem !important;
    font-size: 16px !important;
  }
}

/* Better touch targets for mobile */
@media (hover: none) and (pointer: coarse) {
  button, a {
    min-height: 44px;
    min-width: 44px;
  }
  
  .clickable {
    min-height: 44px;
    min-width: 44px;
  }
}

/* Smooth transitions for all interactive elements */
button, input, select {
  transition: all 0.2s ease;
}

/* Better scrollbar styling */
::-webkit-scrollbar {
  width: 4px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.2);
}
"""

# Append animations to the CSS file
content += animations

with open("src/app/globals.css", "w", encoding="utf-8-sig") as f:
    f.write(content)

print("Animations added to globals.css!")
print("Total CSS lines:", content.count('\n'))
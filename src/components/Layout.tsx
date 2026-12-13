import React, { useState } from "react";
import { NavLink, Link } from "react-router-dom";
import {
  BookOpen,
  Flower2,
  Home,
  Menu,
  Sparkles,
  X,
} from "lucide-react";
import { BotanicalLogo } from "./BotanicalLogo";

const NAV_ITEMS = [
  { to: "/", label: "Home", icon: Home },
  { to: "/classifier", label: "AI Classifier", icon: Sparkles },
  { to: "/explore", label: "Explore Flowers", icon: Flower2 },
];

export function Layout({ children }: { children: React.ReactNode }) {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="min-h-screen flex flex-col lavender-grid-bg text-slate-900">
      <header className="sticky top-0 z-40 border-b border-violet-200/70 bg-white/85 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2.5 shrink-0 group">
            <BotanicalLogo className="w-9 h-9 transition-transform duration-200 group-hover:scale-105" />
            <span className="font-serif text-xl font-bold tracking-tight text-violet-950">
              Iris AI
            </span>
          </Link>

          <nav className="hidden lg:flex items-center gap-1" aria-label="Main navigation">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === "/"}
                  className={({ isActive }) =>
                    `inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-sm font-medium transition-all duration-150 ${
                      isActive
                        ? "bg-violet-600 text-white shadow-sm shadow-violet-300"
                        : "text-slate-600 hover:text-violet-900 hover:bg-violet-50"
                    }`
                  }
                >
                  <Icon className="w-4 h-4" />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
          </nav>

          <div className="flex items-center gap-2 lg:hidden">
            <Link
              to="/classifier"
              className="px-3 py-1.5 rounded-xl bg-violet-600 text-white text-xs font-semibold shadow-sm"
            >
              Classify
            </Link>
            <button
              type="button"
              onClick={() => setMobileOpen((prev) => !prev)}
              className="p-2 rounded-xl border border-violet-200 text-violet-900 hover:bg-violet-50"
              aria-label="Toggle navigation menu"
            >
              {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {mobileOpen && (
          <nav
            className="lg:hidden border-t border-violet-100 bg-white/95 px-4 py-3 space-y-1 animate-fade-up"
            aria-label="Mobile navigation"
          >
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === "/"}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) =>
                    `flex items-center justify-between px-3 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                      isActive
                        ? "bg-violet-600 text-white"
                        : "text-slate-700 hover:bg-violet-50 hover:text-violet-900"
                    }`
                  }
                >
                  <span className="flex items-center gap-2.5">
                    <Icon className="w-4 h-4" />
                    {item.label}
                  </span>
                </NavLink>
              );
            })}
          </nav>
        )}
      </header>

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>

      <footer className="border-t border-violet-200/70 bg-white/80 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex flex-col md:flex-row items-start md:items-center justify-between gap-4 text-xs text-slate-600">
          <div className="flex items-center gap-2.5">
            <BookOpen className="w-4 h-4 text-violet-600 shrink-0" />
            <span>
              <strong>Iris AI</strong> · Intelligent Botanical Classification System ·
              Scikit-learn Tabular ML &amp; PyTorch ResNet18 Vision
            </span>
          </div>
          <div className="flex flex-wrap items-center gap-4 text-slate-500">
            <Link to="/classifier" className="hover:text-violet-700 transition-colors">
              Classifier
            </Link>
            <Link to="/explore" className="hover:text-violet-700 transition-colors">
              Explore
            </Link>
            <span>·</span>
            <span>&copy; 2026 Iris AI</span>
          </div>
        </div>
      </footer>
    </div>
  );
}

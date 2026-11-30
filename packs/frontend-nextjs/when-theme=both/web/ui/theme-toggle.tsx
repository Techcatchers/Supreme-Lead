"use client";

// The project's two themes (DESIGN.md, decided at project start). The OS picks first, through the
// layout's script before the first paint; a choice made here is kept in localStorage.
import { useSyncExternalStore } from "react";

import { Button } from "./button";

type Theme = "light" | "dark";

const root = () => document.documentElement;
const current = (): Theme => (root().dataset.theme === "dark" ? "dark" : "light");
const subscribe = (onChange: () => void) => {
  const observer = new MutationObserver(onChange);
  observer.observe(root(), { attributes: true, attributeFilter: ["data-theme"] });
  return () => {
    observer.disconnect();
  };
};

export function ThemeToggle() {
  const theme = useSyncExternalStore(subscribe, current, (): Theme => "light");
  const dark = theme === "dark";
  return (
    <Button
      variant="ghost"
      aria-pressed={dark}
      onPress={() => {
        const next: Theme = dark ? "light" : "dark";
        root().dataset.theme = next;
        localStorage.setItem("theme", next);
      }}
    >
      Dark theme
    </Button>
  );
}

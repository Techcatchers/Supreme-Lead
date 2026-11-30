import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";

import { ThemeToggle } from "./theme-toggle";

afterEach(() => {
  document.documentElement.dataset.theme = "light";
  localStorage.clear();
});

test("the toggle switches the theme, says it is pressed and keeps the choice", async () => {
  document.documentElement.dataset.theme = "light";
  render(<ThemeToggle />);
  const toggle = screen.getByRole("button", { name: "Dark theme" });
  expect(toggle.getAttribute("aria-pressed")).toBe("false");
  fireEvent.click(toggle);
  expect(document.documentElement.dataset.theme).toBe("dark");
  expect(localStorage.getItem("theme")).toBe("dark");
  expect(
    (await screen.findByRole("button", { name: "Dark theme" })).getAttribute("aria-pressed"),
  ).toBe("true");
});

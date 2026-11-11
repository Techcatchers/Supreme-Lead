import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";

import Home from "./page";

test("home shows the product name as the page heading", () => {
  render(<Home />);
  expect(screen.getByRole("heading", { level: 1, name: "@@PROJECT_NAME@@" })).toBeDefined();
});

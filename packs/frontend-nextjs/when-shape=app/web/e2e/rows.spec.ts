// The row-alignment check on a list that lines up and on one that doesn't, at each width. For every
// repeated list or table the app ships, copy the first test: go to the real page, pick its rows, name
// its cells, and serve one row with an optional value missing.
import { expect, test } from "@playwright/test";
import { misaligned } from "./fixtures/rows";
import { WIDTHS } from "./fixtures/shots";

const ORDERS = [
  {
    title: "Order 1042: twelve boxes of paper, with a long note that wraps",
    total: "1,240.00",
    flag: "Overdue",
  },
  { title: "Order 1043", total: "80.00", flag: "" }, // the optional value is missing
  { title: "Order 1044", total: "12,450.50", flag: "Paid" },
];
const CELLS = { title: "a", total: "[data-cell=total]", flag: "[data-cell=flag]" };

// The pattern: one grid on the list, each row on its tracks (subgrid), fixed rem tracks for short cells.
const GRID = "display:grid;grid-template-columns:minmax(0,1fr) 6rem 5rem;column-gap:1rem";
const SUBGRID = "display:grid;grid-column:1/-1;grid-template-columns:subgrid";
// The mistake: each row sizes its own columns to its content.
const FLEX = "display:flex;column-gap:1rem";

const html = (ul: string, li: string) =>
  `<!doctype html><html lang="en"><title>Orders</title><ul style="${ul};list-style:none;padding:0">${ORDERS.map(
    (o) =>
      `<li style="${li}"><a href="#">${o.title}</a><span data-cell="total">${o.total}</span><span data-cell="flag">${o.flag}</span></li>`,
  ).join("")}</ul></html>`;

for (const { label, width, height } of WIDTHS) {
  test(`rows on a shared grid line up at ${label}`, async ({ page }) => {
    await page.setViewportSize({ width, height });
    await page.setContent(html(GRID, SUBGRID));
    expect(await misaligned(page.getByRole("listitem"), CELLS)).toEqual([]);
  });

  test(`rows sized to their content fail the check at ${label}`, async ({ page }) => {
    await page.setViewportSize({ width, height });
    await page.setContent(html("display:block", FLEX));
    expect(await misaligned(page.getByRole("listitem"), CELLS)).toContain("total");
  });
}

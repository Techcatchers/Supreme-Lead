// The row-alignment check (docs/guidelines/frontend.md §8): in a repeated list or table, each cell
// starts at the same x on every row, including a row where an optional value is missing.
import type { Locator } from "@playwright/test";

/** The names of the cells whose left edge differs between rows. `cells` maps a name to a selector
 * inside each row. A cell a row leaves out counts as moved: an empty value keeps its cell. */
export async function misaligned(rows: Locator, cells: Record<string, string>): Promise<string[]> {
  const lefts = await rows.evaluateAll(
    (items, selectors) =>
      items.map((row) =>
        Object.values(selectors).map((s) =>
          Math.round(row.querySelector(s)?.getBoundingClientRect().left ?? -1),
        ),
      ),
    cells,
  );
  return Object.keys(cells).filter((_, i) => new Set(lefts.map((row) => row[i])).size > 1);
}

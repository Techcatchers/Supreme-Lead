// The shot runner the screen specs share (docs/guidelines/frontend.md §8): each state at the three
// widths, checked with axe at 0 violations (WCAG 2.0 to 2.2, A and AA) and, on the phone, for sideways
// scroll. Set SHOTS_DIR to a folder outside the repo to also save a full-page screenshot of each state.
import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Locator, type Page } from "@playwright/test";

interface Shot {
  name: string;
  url: string;
  /** What shows the state has rendered, e.g. `(page) => page.getByRole("heading", { level: 1 })`. */
  ready: (page: Page) => Locator;
  /** Before the page loads: mocked API routes for the empty, error or loading state. */
  before?: (page: Page) => Promise<void>;
  /** After it renders: steps to reach the state, such as opening a menu. */
  act?: (page: Page) => Promise<void>;
}

/** Desktop, the 55rem breakpoint, and a phone. */
@@IF shape=app@@export @@ENDIF_INLINE@@const WIDTHS = [
  { label: "1440", width: 1440, height: 900 },
  { label: "880", width: 880, height: 900 },
  { label: "390", width: 390, height: 844 },
];

@@IF theme=both@@
/** Both themes. On a first visit the app follows the OS, so the emulated colour scheme picks one. */
const THEMES = ["light", "dark"] as const;
@@ENDIF@@
@@IF theme=dark@@
const THEMES = ["dark"] as const;
@@ENDIF@@
@@IF !theme=dark@@
@@IF !theme=both@@
const THEMES = ["light"] as const;
@@ENDIF@@
@@ENDIF@@

/** Waits for finite animations and transitions to end, so axe measures the colours people see (mid-fade
 * text reads as low contrast). Endless ones, like spinners, are skipped, and the wait is capped. */
async function settled(page: Page): Promise<void> {
  await page.evaluate(async () => {
    const running = document
      .getAnimations()
      .filter(
        (a) => a.playState === "running" && a.effect?.getComputedTiming().iterations !== Infinity,
      );
    const done = Promise.all(running.map((a) => a.finished.catch(() => undefined)));
    await Promise.race([done, new Promise((resolve) => setTimeout(resolve, 3000))]);
  });
}

export async function noAxeViolations(page: Page): Promise<void> {
  await settled(page);
  const { violations } = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
    // React Aria's live announcer can keep a pending button's message for a few seconds after the
    // button is gone. It's the library's node, not our markup.
    .exclude("[data-live-announcer]")
    .analyze();
  expect(
    violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`),
  ).toEqual([]);
}

export function runShots(shots: Shot[]): void {
  for (const shot of shots) {
    for (const size of WIDTHS) {
      for (const theme of THEMES) {
        test(`${shot.name} at ${size.label}, ${theme}: 0 axe violations`, async ({ page }) => {
          await page.setViewportSize({ width: size.width, height: size.height });
          await page.emulateMedia({ colorScheme: theme });
          if (shot.before) await shot.before(page);
          await page.goto(shot.url);
          await expect(shot.ready(page)).toBeVisible();
          if (shot.act) await shot.act(page);
          await noAxeViolations(page);
          if (size.width < 400) {
            const sideways = await page.evaluate(
              () => document.documentElement.scrollWidth > window.innerWidth,
            );
            expect(sideways, `${shot.url} scrolls sideways at ${size.label}`).toBe(false);
          }
          const dir = process.env.SHOTS_DIR;
          if (dir)
            await page.screenshot({
              path: `${dir}/${shot.name}-${size.label}-${theme}.png`,
              fullPage: true,
            });
        });
      }
    }
  }
}

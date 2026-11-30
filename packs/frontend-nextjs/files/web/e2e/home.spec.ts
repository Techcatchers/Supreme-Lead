import { runShots } from "./fixtures/shots";

runShots([{ name: "home", url: "/", ready: (page) => page.getByRole("heading", { level: 1 }) }]);

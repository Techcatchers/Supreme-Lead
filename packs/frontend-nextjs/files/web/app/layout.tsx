import type { Metadata } from "next";
import { @@FONT_IMPORT@@ } from "next/font/google";
@@IF theme=both@@
import Script from "next/script";
@@ENDIF@@
import type { ReactNode } from "react";

import { UiProviders } from "@/ui/providers";

import "./globals.css";

const font = @@FONT_IMPORT@@({ subsets: ["latin"], variable: "--font-brand" });

export const metadata: Metadata = {
  title: "@@PROJECT_NAME@@",
  description: "@@PROJECT_DESCRIPTION@@",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
@@IF !theme=both@@
    <html lang="en" className={font.variable} data-theme="@@IF theme=dark@@dark@@ENDIF_INLINE@@@@IF theme=light@@light@@ENDIF_INLINE@@">
      <body>
@@ENDIF@@
@@IF theme=both@@
    // data-theme is the user's choice, else the OS's, set before the first paint (no flash)
    <html lang="en" className={font.variable} data-theme="light" suppressHydrationWarning>
      <body>
        <Script id="theme" strategy="beforeInteractive">
          {`try{var t=localStorage.getItem("theme");document.documentElement.dataset.theme=t==="dark"||t==="light"?t:matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"}catch(e){}`}
        </Script>
@@ENDIF@@
        <UiProviders>{children}</UiProviders>
      </body>
    </html>
  );
}

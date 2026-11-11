import type { Metadata } from "next";
import { @@FONT_IMPORT@@ } from "next/font/google";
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
    <html lang="en" className={font.variable} data-theme="light">
      <body>
        <UiProviders>{children}</UiProviders>
      </body>
    </html>
  );
}

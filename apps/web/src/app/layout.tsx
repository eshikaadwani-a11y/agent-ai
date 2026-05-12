import type { Metadata, Viewport } from "next";
import { GeistSans } from "geist/font/sans";
import { GeistMono } from "geist/font/mono";
import "./globals.css";
import { Providers } from "./providers";

export const metadata: Metadata = {
  title: "ForgeOS — Multi-Agent Autonomous Software Engineering Platform",
  description:
    "Describe what you want. A team of AI engineers plans, designs, generates, tests, and improves it — autonomously.",
  metadataBase: new URL("https://forgeos.dev"),
  openGraph: {
    title: "ForgeOS",
    description: "Multi-agent autonomous software engineering platform.",
    type: "website",
  },
};

export const viewport: Viewport = {
  themeColor: "#0a0a0f",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark" suppressHydrationWarning>
      <body
        className={`${GeistSans.variable} ${GeistMono.variable} font-sans`}
      >
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}

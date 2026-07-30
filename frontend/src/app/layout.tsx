import type { Metadata } from "next";
import "../styles/globals.css";
import Providers from "../store/Providers";

export const metadata: Metadata = {
  title: "TestOps AI",
  description: "AI-orchestrated test execution & failure analytics platform",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}

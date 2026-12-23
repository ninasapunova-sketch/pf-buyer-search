import "./globals.css";
import type { Viewport } from "next";

export const metadata = {
  robots: { index: false, follow: false, noarchive: true, noimageindex: true },
  title: "Property Finder — Buyer Experience Prototype",
};
export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  interactiveWidget: "resizes-content",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <div className="stage">
          <div className="device">{children}</div>
        </div>
      </body>
    </html>
  );
}

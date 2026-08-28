import type { Metadata } from "next";
import "./styles.css";

export const metadata: Metadata = { title: "TVS Credit Sentinel", description: "Lending fraud network intelligence" };

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}

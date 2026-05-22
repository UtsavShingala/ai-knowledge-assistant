import "./globals.css";

export const metadata = {
  title: "AI Knowledge Assistant",
  description: "Ask questions, get answers grounded in your documents.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

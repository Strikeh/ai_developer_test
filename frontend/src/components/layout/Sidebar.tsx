"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { MessageSquare, FileText, History, Settings } from "lucide-react";
import Image from "next/image";

export function Sidebar() {
  const pathname = usePathname();

  const navItems = [
    { label: "Ask", icon: MessageSquare, href: "/" },
    { label: "Documents", icon: FileText, href: "/documents" },
    { label: "History", icon: History, href: "/history" },
    { label: "Settings", icon: Settings, href: "/settings" },
  ];

  return (
    <aside className="w-64 bg-bk-surface border-r border-bk-border h-screen flex flex-col fixed left-0 top-0">
      {/* Logo Area */}
      <div className="h-16 shrink-0 flex items-center px-5 border-b border-bk-border overflow-hidden">
        <Image
          src="/images/logo.png"
          alt="BK Projecten"
          width={180}
          height={56}
          className="object-contain max-h-14 w-auto"
          priority
        />
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-4 py-4 space-y-1">
        {navItems.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-full text-sm font-medium transition-colors ${
                isActive
                  ? "bg-bk-yellow text-white shadow-sm shadow-bk-yellow/20"
                  : "text-gray-600 hover:bg-gray-100 hover:text-gray-900 transparent"
              }`}
            >
              <item.icon
                className={`h-4 w-4 ${isActive ? "text-white" : "text-gray-400"}`}
              />
              {item.label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}

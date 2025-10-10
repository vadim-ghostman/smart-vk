import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useTranslation } from "react-i18next";
import { useAppState } from "../hooks/useAppState";
import {
  Menu,
  X,
  User,
  Settings,
  LogOut,
  ChevronDown,
  LayoutDashboard,
  Users,
  FileText,
  FolderOpen,
  Monitor,
  BarChart3,
  FileCheck,
  TestTube,
  ClipboardList,
  Eye,
  BookOpen,
} from "lucide-react";
import { cn } from "../utils/cn";

interface AppShellProps {
  children: React.ReactNode;
}

interface NavItem {
  label: string;
  path: string;
  icon: React.ComponentType<{ className?: string }>;
  roles: string[];
  badge?: number;
}

export const AppShell: React.FC<AppShellProps> = ({ children }) => {
  const { t } = useTranslation();
  const { user, logout } = useAppState();
  const pathname = usePathname();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [profileMenuOpen, setProfileMenuOpen] = useState(false);
  const profileMenuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        profileMenuRef.current &&
        !profileMenuRef.current.contains(event.target as Node)
      ) {
        setProfileMenuOpen(false);
      }
    };

    if (profileMenuOpen) {
      document.addEventListener("mousedown", handleClickOutside);
    }

    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [profileMenuOpen]);

  useEffect(() => {
    setSidebarOpen(false);
  }, [pathname]);

  const getNavigationItems = (): NavItem[] => {
    const currentPath = pathname;
    const pathSegments = currentPath.split("/").filter(Boolean);
    const currentRole = pathSegments[0] || "admin";

    const baseItems: NavItem[] = [
      {
        label: "Dashboard",
        path: `/${currentRole}/dashboard`,
        icon: LayoutDashboard,
        roles: ["admin", "gestor", "komisia", "uchadzac"],
      },
    ];

    const roleSpecificItems: Record<string, NavItem[]> = {
      admin: [
        {
          label: "VK Management",
          path: "/admin/vk",
          icon: Users,
          roles: ["admin"],
        },
        {
          label: "User Management",
          path: "/admin/users",
          icon: Users,
          roles: ["admin"],
        },
        {
          label: "Test Library",
          path: "/admin/tests",
          icon: TestTube,
          roles: ["admin"],
        },
        {
          label: "File Storage",
          path: "/admin/files",
          icon: FolderOpen,
          roles: ["admin"],
        },
        {
          label: "Live Monitoring",
          path: "/admin/monitoring",
          icon: Monitor,
          roles: ["admin"],
        },
        {
          label: "Evaluation Setup",
          path: "/admin/evaluation",
          icon: BarChart3,
          roles: ["admin"],
        },
        {
          label: "Documents",
          path: "/admin/documents",
          icon: FileCheck,
          roles: ["admin"],
        },
      ],
      gestor: [
        {
          label: "Test Builder",
          path: "/gestor/builder",
          icon: TestTube,
          roles: ["gestor"],
        },
        {
          label: "Approval Queue",
          path: "/gestor/queue",
          icon: ClipboardList,
          roles: ["gestor"],
          badge: 3,
        },
      ],
      komisia: [
        {
          label: "Candidate List",
          path: "/komisia/candidates",
          icon: Users,
          roles: ["komisia"],
        },
        {
          label: "Evaluation Matrix",
          path: "/komisia/evaluation",
          icon: BarChart3,
          roles: ["komisia"],
        },
        {
          label: "Review Board",
          path: "/komisia/review",
          icon: Eye,
          roles: ["komisia"],
        },
      ],
      uchadzac: [
        {
          label: "Test Runner",
          path: "/uchadzac/tests",
          icon: TestTube,
          roles: ["uchadzac"],
        },
        {
          label: "Test Results",
          path: "/uchadzac/results",
          icon: BarChart3,
          roles: ["uchadzac"],
        },
      ],
    };

    return [
      ...baseItems,
      ...(roleSpecificItems[currentRole] || roleSpecificItems.admin),
    ];
  };

  const navigationItems = user ? getNavigationItems() : [];

  const handleLogout = () => {
    logout();
    setProfileMenuOpen(false);
  };

  const handleBrandingClick = () => {
    window.location.href = "/";
    setSidebarOpen(false);
  };

  return (
    <div className="min-h-screen relative overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-br from-slate-50 via-white to-gray-100">
        <div className="absolute inset-0 bg-gradient-to-tr from-teal-100/30 via-transparent to-cyan-100/20"></div>
        <div className="absolute inset-0 bg-gradient-to-bl from-transparent via-teal-50/20 to-transparent"></div>
      </div>

      <div className="absolute top-20 left-10 w-32 h-32 bg-teal-200/20 rounded-full blur-xl animate-pulse"></div>
      <div className="absolute top-40 right-20 w-24 h-24 bg-cyan-300/20 rounded-full blur-lg animate-pulse delay-1000"></div>
      <div className="absolute bottom-20 left-1/4 w-40 h-40 bg-teal-100/15 rounded-full blur-2xl animate-pulse delay-2000"></div>
      <div className="absolute bottom-40 right-1/3 w-28 h-28 bg-cyan-200/20 rounded-full blur-xl animate-pulse delay-500"></div>

      <header className="fixed top-0 left-0 right-0 z-30 backdrop-blur-xl bg-white/80 shadow-md">
        <div className="flex items-center justify-between h-16 pr-6">
          <div className="flex items-center">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-md text-gray-400 hover:text-gray-600 hover:bg-gray-100"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div
              className="flex items-center ml-2 sm:ml-4"
              onClick={handleBrandingClick}
            >
              <div className="w-8 h-8 rounded-lg flex items-center justify-center overflow-hidden mr-3">
                <img
                  src="/logo.png"
                  alt="Výberko Logo"
                  className="w-full h-full object-contain"
                />
              </div>
              <h1 className="text-lg sm:text-xl font-semibold text-gray-900 truncate">
                Výberko - Systém pre správu výberových konaní
              </h1>
            </div>
          </div>

          <div className="flex items-center space-x-2 sm:space-x-4">
            <div className="relative" ref={profileMenuRef}>
              <button
                onClick={() => setProfileMenuOpen(!profileMenuOpen)}
                className="flex items-center space-x-2 p-2 rounded-lg hover:bg-gray-100"
              >
                <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center">
                  <span className="text-white font-medium text-sm">
                    {user?.name?.charAt(0).toUpperCase()}
                  </span>
                </div>
                <div className="hidden sm:block text-left">
                  <p className="text-sm font-medium text-gray-900">
                    {user?.name}
                  </p>
                  <p className="text-xs text-gray-500">{user?.email}</p>
                </div>
                <ChevronDown
                  className={cn(
                    "w-4 h-4 text-gray-400 transition-transform",
                    profileMenuOpen && "rotate-180",
                  )}
                />
              </button>

              {profileMenuOpen && (
                <div className="absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-gray-200 py-1 z-50">
                  <Link
                    href="/profile"
                    className="flex items-center px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                    onClick={() => setProfileMenuOpen(false)}
                  >
                    <User className="w-4 h-4 mr-3" />
                    Profile
                  </Link>
                  <Link
                    href="/settings"
                    className="flex items-center px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                    onClick={() => setProfileMenuOpen(false)}
                  >
                    <Settings className="w-4 h-4 mr-3" />
                    Settings
                  </Link>
                  <div className="border-t border-gray-100 my-1"></div>
                  <button
                    onClick={handleLogout}
                    className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                  >
                    <LogOut className="w-4 h-4 mr-3" />
                    Logout
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      <div className="relative z-20 min-h-screen flex pt-16">
        {sidebarOpen && (
          <div
            className="fixed inset-0 z-40 bg-black bg-opacity-50 lg:hidden"
            onClick={() => setSidebarOpen(false)}
          />
        )}

        <div
          className={cn(
            "fixed inset-y-0 left-0 z-35 w-64 backdrop-blur-xl bg-white/80 border-r border-teal-200/30 shadow-lg transform transition-transform duration-300 ease-in-out lg:translate-x-0 lg:flex lg:flex-col",
            sidebarOpen ? "translate-x-0" : "-translate-x-full",
          )}
        >
          <div className="flex items-center justify-between h-16 px-6 border-b border-gray-200 flex-shrink-0"></div>

          <nav className="flex-1 overflow-y-auto py-6">
            <div className="px-3 space-y-1">
              {navigationItems.map((item) => {
                const isActive = pathname === item.path;
                return (
                  <Link
                    key={item.path}
                    href={item.path}
                    className={cn(
                      "group flex items-center px-3 py-2 text-sm font-medium rounded-lg transition-colors duration-200",
                      isActive
                        ? "bg-blue-100 text-blue-700"
                        : "text-gray-700 hover:text-gray-900 hover:bg-gray-100",
                    )}
                  >
                    <item.icon
                      className={cn(
                        "w-5 h-5 mr-3 flex-shrink-0",
                        isActive
                          ? "text-blue-600"
                          : "text-gray-400 group-hover:text-gray-600",
                      )}
                    />
                    <span className="flex-1 truncate">{item.label}</span>
                    {item.badge && (
                      <span className="ml-2 inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800 flex-shrink-0">
                        {item.badge}
                      </span>
                    )}
                  </Link>
                );
              })}
            </div>
          </nav>

          <div className="flex-shrink-0 p-4 border-t border-gray-200">
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center">
                <span className="text-white font-medium text-sm">
                  {user?.name?.charAt(0).toUpperCase()}
                </span>
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-900 truncate">
                  {user?.name}
                </p>
                <p className="text-xs text-gray-500 truncate">{user?.email}</p>
              </div>
            </div>
          </div>
        </div>

        <div className="flex-1 flex flex-col min-w-0 lg:ml-64">
          <main className="flex-1 overflow-y-auto">
            <div className="p-4 sm:p-10 relative">{children}</div>
          </main>
        </div>
      </div>
    </div>
  );
};

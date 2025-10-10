"use client";

import { useEffect } from "react";
import { useRouter, usePathname } from "next/navigation";
import { useCurrentUser } from "../hooks/api/auth";
import {
  isProtectedRoute,
  isLoginRoute,
  getDashboardRoute,
} from "../utils/routeUtils";

interface RouteProtectionProps {
  children: React.ReactNode;
}

export const RouteProtection = ({ children }: RouteProtectionProps) => {
  const router = useRouter();
  const pathname = usePathname();
  const { data: currentUser, isLoading } = useCurrentUser();

  useEffect(() => {
    if (isLoading) return;

    const isAuthenticated = !!currentUser;
    const isProtected = isProtectedRoute(pathname);
    const isLogin = isLoginRoute(pathname);

    if (!isAuthenticated && isProtected) {
      router.push("/login");
    } else if (isAuthenticated && isLogin) {
      const dashboardRoute = getDashboardRoute(
        currentUser.roles.map((role) => role.name),
      );
      router.push(dashboardRoute);
    }
  }, [currentUser, isLoading, pathname, router]);

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-indigo-600"></div>
      </div>
    );
  }

  return <>{children}</>;
};

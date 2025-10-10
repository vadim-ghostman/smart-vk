import { Role } from "../types";

export const getDashboardRoute = (roles: string[]): string => {
  const rolePriority: Role[] = ["admin", "gestor", "komisia", "uchadzac"];

  const primaryRole = rolePriority.find((role) =>
    roles.some((userRole) => userRole.toLowerCase() === role.toLowerCase()),
  );

  switch (primaryRole) {
    case "admin":
      return "/admin/dashboard";
    case "gestor":
      return "/gestor/dashboard";
    case "komisia":
      return "/komisia/dashboard";
    case "uchadzac":
      return "/uchadzac/dashboard";
    default:
      return "/admin/dashboard";
  }
};

export const isProtectedRoute = (pathname: string): boolean => {
  const publicRoutes = ["/login"];
  return !publicRoutes.includes(pathname);
};

export const isLoginRoute = (pathname: string): boolean => {
  return pathname === "/login";
};

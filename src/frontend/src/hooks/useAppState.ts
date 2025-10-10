import { useState, useCallback } from "react";
import { VKHeader, AppState } from "../types";

const mockUser = {
  id: "1",
  email: "user@example.com",
  name: "Smart VK User",
  isActive: true,
  lastLogin: new Date(),
  twoFactorEnabled: false,
  mustChangePassword: false,
  sessions: [
    {
      id: "1",
      device: "Chrome on Windows",
      location: "Bratislava, Slovakia",
      lastActivity: new Date(),
      isCurrent: true,
    },
  ],
};

const mockVKHeaders: VKHeader[] = [
  {
    id: "1",
    title: "Výberové konanie č. 2024/001",
    subtitle: "Senior Developer",
    organization: "Smart VK System",
    position: "Senior Developer",
    location: "Bratislava",
    startDate: new Date("2024-01-15"),
    endDate: new Date("2024-02-15"),
    applicationDeadline: new Date("2024-02-01"),
    testDate: new Date("2024-02-10"),
    status: "active",
    isEditable: true,
  },
  {
    id: "2",
    title: "Výberové konanie č. 2024/002",
    subtitle: "Project Manager",
    organization: "Smart VK System",
    position: "Project Manager",
    location: "Košice",
    startDate: new Date("2024-02-01"),
    endDate: new Date("2024-03-01"),
    applicationDeadline: new Date("2024-02-15"),
    testDate: new Date("2024-02-20"),
    status: "draft",
    isEditable: true,
  },
];

export const useAppState = (): AppState => {
  const [user, setUser] = useState<typeof mockUser | null>(mockUser);
  const [selectedVK, setSelectedVK] = useState<VKHeader | null>(
    mockVKHeaders[0],
  );
  const [availableVKs] = useState<VKHeader[]>(mockVKHeaders);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const login = useCallback(
    async (email: string, password: string): Promise<boolean> => {
      setIsLoading(true);
      setError(null);

      try {
        await new Promise((resolve) => setTimeout(resolve, 1000));
        setUser(mockUser);
        return true;
      } catch (err) {
        setError("Login failed");
        return false;
      } finally {
        setIsLoading(false);
      }
    },
    [],
  );

  const logout = useCallback(() => {
    setUser(null);
    setSelectedVK(null);
    setError(null);
  }, []);

  const selectVK = useCallback((vk: VKHeader) => {
    setSelectedVK(vk);
  }, []);

  const updateUser = useCallback((updatedUser: typeof mockUser) => {
    setUser(updatedUser);
  }, []);

  const updateVK = useCallback((updatedVK: VKHeader) => {
    setSelectedVK(updatedVK);
  }, []);

  return {
    user,
    selectedVK,
    availableVKs,
    isLoading,
    error,
    login,
    logout,
    selectVK,
    updateUser,
    updateVK,
  };
};

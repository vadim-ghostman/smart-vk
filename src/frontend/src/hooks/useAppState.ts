import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { VKHeader, AppState } from "../types";
import { useCurrentUser, useLogin, useLogout, useVKs } from "./api";
import { UserAccountResponse } from "../types/api";

const convertApiUser = (apiUser: UserAccountResponse) => ({
  id: apiUser.id,
  email: apiUser.email,
  name: apiUser.person
    ? `${apiUser.person.first_name} ${apiUser.person.last_name}`.trim()
    : "Unknown User",
  isActive: apiUser.status === "active",
  lastLogin: new Date(apiUser.updated_at),
  twoFactorEnabled: false,
  mustChangePassword: false,
  sessions: [],
});

const convertApiVK = (apiVK: any): VKHeader => ({
  id: apiVK.id,
  title: apiVK.title,
  subtitle: apiVK.description,
  organization: apiVK.organization_id,
  position: apiVK.position,
  location: apiVK.location,
  startDate: new Date(apiVK.start_date),
  endDate: new Date(apiVK.end_date),
  applicationDeadline: new Date(apiVK.application_deadline),
  testDate: apiVK.test_date
    ? new Date(apiVK.test_date)
    : new Date(apiVK.end_date),
  status: apiVK.status,
  isEditable: true,
});

export const useAppState = (): AppState => {
  const [selectedVK, setSelectedVK] = useState<VKHeader | null>(null);
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  const {
    data: currentUser,
    isLoading: userLoading,
    error: userError,
  } = useCurrentUser();
  const { data: vksData, isLoading: vksLoading, error: vksError } = useVKs();
  const loginMutation = useLogin();
  const logoutMutation = useLogout();

  const user = currentUser ? convertApiUser(currentUser) : null;
  const availableVKs = vksData ? vksData.map(convertApiVK) : [];
  const isLoading =
    userLoading ||
    vksLoading ||
    loginMutation.isPending ||
    logoutMutation.isPending;

  if (userError && !error) setError("Failed to load user data");
  if (vksError && !error) setError("Failed to load VK data");

  const login = useCallback(
    async (
      email: string,
      password: string,
      mfaCode?: string,
    ): Promise<{ success: boolean; requiresMfa?: boolean }> => {
      setError(null);
      try {
        await loginMutation.mutateAsync({ email, password, mfa_code: mfaCode });
        return { success: true };
      } catch (err: any) {
        const errorMessage =
          err?.message || err?.details?.detail || "Login failed";

        if (errorMessage.includes("MFA code required for this account")) {
          return { success: false, requiresMfa: true };
        }

        setError(errorMessage);
        return { success: false };
      }
    },
    [loginMutation],
  );

  const logout = useCallback(async () => {
    setError(null);
    try {
      await logoutMutation.mutateAsync();
      setSelectedVK(null);
      router.push("/login");
    } catch (err: any) {
      setError(err.message || "Logout failed");
      router.push("/login");
    }
  }, [logoutMutation, router]);

  const selectVK = useCallback((vk: VKHeader) => {
    setSelectedVK(vk);
  }, []);

  const updateUser = useCallback((updatedUser: any) => {}, []);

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

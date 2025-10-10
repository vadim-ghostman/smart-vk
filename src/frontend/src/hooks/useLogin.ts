import { useCallback, useState } from "react";
import { useLogin as useLoginMutation, useCurrentUser } from "./api/auth";
import { UserAccountResponse } from "../types/api";

export const useLogin = () => {
  const [error, setError] = useState<string | null>(null);
  const loginMutation = useLoginMutation();
  const { refetch: refetchUser } = useCurrentUser();

  const login = useCallback(
    async (
      email: string,
      password: string,
      mfaCode?: string,
    ): Promise<{
      success: boolean;
      requiresMfa?: boolean;
      user?: UserAccountResponse;
    }> => {
      setError(null);
      try {
        await loginMutation.mutateAsync({ email, password, mfa_code: mfaCode });

        const userResult = await refetchUser();
        const user = userResult.data;

        return { success: true, user };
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
    [loginMutation, refetchUser],
  );

  return {
    login,
    isLoading: loginMutation.isPending,
    error,
  };
};

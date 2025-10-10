import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../../lib/api";
import {
  LoginRequest,
  Token,
  PasswordChange,
  SessionResponse,
  UserAccountResponse,
} from "../../types/api";

export const useLogin = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: LoginRequest): Promise<Token> => {
      const response = await apiClient.post<Token>("/auth/login", data);
      apiClient.setToken(response.access_token);
      return response;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
    },
  });
};

export const useLogout = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (): Promise<void> => {
      await apiClient.post("/auth/logout");
      apiClient.setToken(null);
    },
    onSuccess: () => {
      queryClient.clear();
    },
  });
};

export const useChangePassword = () => {
  return useMutation({
    mutationFn: async (data: PasswordChange): Promise<{ message: string }> => {
      return apiClient.post("/auth/change-password", data);
    },
  });
};

export const useCurrentUser = () => {
  return useQuery({
    queryKey: ["auth", "me"],
    queryFn: async (): Promise<UserAccountResponse> => {
      return apiClient.get("/auth/me");
    },
    retry: false,
    enabled:
      typeof window !== "undefined" && !!localStorage.getItem("auth_token"),
  });
};

export const useUserSessions = () => {
  return useQuery({
    queryKey: ["auth", "sessions"],
    queryFn: async (): Promise<SessionResponse[]> => {
      return apiClient.get("/auth/sessions");
    },
  });
};

export const useTerminateSession = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (sessionId: string): Promise<{ message: string }> => {
      return apiClient.delete(`/auth/sessions/${sessionId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["auth", "sessions"] });
    },
  });
};

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../../lib/api";
import {
  UserAccountResponse,
  UserAccountCreate,
  UserAccountUpdate,
  UserAccountBulkCreate,
} from "../../types/api";

export const useCreateUser = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (
      data: UserAccountCreate,
    ): Promise<UserAccountResponse> => {
      return apiClient.post("/users", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] });
    },
  });
};

export const useCreateUsersBulk = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (
      data: UserAccountBulkCreate,
    ): Promise<UserAccountResponse[]> => {
      return apiClient.post("/users/bulk", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] });
    },
  });
};

export const useUpdateUser = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      userId,
      data,
    }: {
      userId: string;
      data: UserAccountUpdate;
    }): Promise<UserAccountResponse> => {
      return apiClient.patch(`/users/${userId}`, data);
    },
    onSuccess: (_, { userId }) => {
      queryClient.invalidateQueries({ queryKey: ["users"] });
      queryClient.invalidateQueries({ queryKey: ["users", userId] });
    },
  });
};

export const useDeleteUser = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (userId: string): Promise<void> => {
      return apiClient.delete(`/users/${userId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] });
    },
  });
};

export const useUsers = (params?: {
  organization_id?: string;
  skip?: number;
  limit?: number;
}) => {
  return useQuery({
    queryKey: ["users", params],
    queryFn: async (): Promise<UserAccountResponse[]> => {
      return apiClient.get("/users", params);
    },
  });
};

export const useUser = (userId: string) => {
  return useQuery({
    queryKey: ["users", userId],
    queryFn: async (): Promise<UserAccountResponse> => {
      return apiClient.get(`/users/${userId}`);
    },
    enabled: !!userId,
  });
};

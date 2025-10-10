import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../../lib/api";
import { VKResponse, VKWithStats, VKCreate, VKUpdate } from "../../types/api";

export const useCreateVK = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: VKCreate): Promise<VKResponse> => {
      return apiClient.post("/vks", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["vks"] });
    },
  });
};

export const useUpdateVK = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      vkId,
      data,
    }: {
      vkId: string;
      data: VKUpdate;
    }): Promise<VKResponse> => {
      return apiClient.patch(`/vks/${vkId}`, data);
    },
    onSuccess: (_, { vkId }) => {
      queryClient.invalidateQueries({ queryKey: ["vks"] });
      queryClient.invalidateQueries({ queryKey: ["vks", vkId] });
    },
  });
};

export const useDeleteVK = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (vkId: string): Promise<void> => {
      return apiClient.delete(`/vks/${vkId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["vks"] });
    },
  });
};

export const useVKs = (params?: {
  organization_id?: string;
  skip?: number;
  limit?: number;
}) => {
  return useQuery({
    queryKey: ["vks", params],
    queryFn: async (): Promise<VKWithStats[]> => {
      return apiClient.get("/vks", params);
    },
    enabled:
      typeof window !== "undefined" && !!localStorage.getItem("auth_token"),
  });
};

export const useVK = (vkId: string) => {
  return useQuery({
    queryKey: ["vks", vkId],
    queryFn: async (): Promise<VKResponse> => {
      return apiClient.get(`/vks/${vkId}`);
    },
    enabled:
      !!vkId &&
      typeof window !== "undefined" &&
      !!localStorage.getItem("auth_token"),
  });
};

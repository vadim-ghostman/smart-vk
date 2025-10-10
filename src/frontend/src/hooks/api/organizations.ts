import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../../lib/api";
import {
  OrganizationResponse,
  OrganizationCreate,
  OrganizationUpdate,
} from "../../types/api";

export const useCreateOrganization = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (
      data: OrganizationCreate,
    ): Promise<OrganizationResponse> => {
      return apiClient.post("/organizations", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["organizations"] });
    },
  });
};

export const useUpdateOrganization = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      organizationId,
      data,
    }: {
      organizationId: string;
      data: OrganizationUpdate;
    }): Promise<OrganizationResponse> => {
      return apiClient.patch(`/organizations/${organizationId}`, data);
    },
    onSuccess: (_, { organizationId }) => {
      queryClient.invalidateQueries({ queryKey: ["organizations"] });
      queryClient.invalidateQueries({
        queryKey: ["organizations", organizationId],
      });
    },
  });
};

export const useDeleteOrganization = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (organizationId: string): Promise<void> => {
      return apiClient.delete(`/organizations/${organizationId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["organizations"] });
    },
  });
};

export const useOrganizations = (params?: {
  skip?: number;
  limit?: number;
}) => {
  return useQuery({
    queryKey: ["organizations", params],
    queryFn: async (): Promise<OrganizationResponse[]> => {
      return apiClient.get("/organizations", params);
    },
  });
};

export const useOrganization = (organizationId: string) => {
  return useQuery({
    queryKey: ["organizations", organizationId],
    queryFn: async (): Promise<OrganizationResponse> => {
      return apiClient.get(`/organizations/${organizationId}`);
    },
    enabled: !!organizationId,
  });
};

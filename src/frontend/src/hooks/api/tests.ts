import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../../lib/api";
import {
  TestBankResponse,
  TestBankWithQuestions,
  TestBankCreate,
  TestBankUpdate,
  VKTestAssignmentResponse,
  VKTestAssignmentCreate,
  VKTestAssignmentUpdate,
} from "../../types/api";

export const useCreateTestBank = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: TestBankCreate): Promise<TestBankResponse> => {
      return apiClient.post("/tests/banks", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["test-banks"] });
    },
  });
};

export const useUpdateTestBank = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      testBankId,
      data,
    }: {
      testBankId: string;
      data: TestBankUpdate;
    }): Promise<TestBankResponse> => {
      return apiClient.patch(`/tests/banks/${testBankId}`, data);
    },
    onSuccess: (_, { testBankId }) => {
      queryClient.invalidateQueries({ queryKey: ["test-banks"] });
      queryClient.invalidateQueries({ queryKey: ["test-banks", testBankId] });
    },
  });
};

export const useDeleteTestBank = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (testBankId: string): Promise<void> => {
      return apiClient.delete(`/tests/banks/${testBankId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["test-banks"] });
    },
  });
};

export const useTestBanks = (params?: {
  organization_id?: string;
  owner_user_id?: string;
  skip?: number;
  limit?: number;
}) => {
  return useQuery({
    queryKey: ["test-banks", params],
    queryFn: async (): Promise<TestBankResponse[]> => {
      return apiClient.get("/tests/banks", params);
    },
  });
};

export const useTestBank = (testBankId: string) => {
  return useQuery({
    queryKey: ["test-banks", testBankId],
    queryFn: async (): Promise<TestBankWithQuestions> => {
      return apiClient.get(`/tests/banks/${testBankId}`);
    },
    enabled: !!testBankId,
  });
};

export const useCreateTestAssignment = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (
      data: VKTestAssignmentCreate,
    ): Promise<VKTestAssignmentResponse> => {
      return apiClient.post("/tests/assignments", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["test-assignments"] });
    },
  });
};

export const useUpdateTestAssignment = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      assignmentId,
      data,
    }: {
      assignmentId: string;
      data: VKTestAssignmentUpdate;
    }): Promise<VKTestAssignmentResponse> => {
      return apiClient.patch(`/tests/assignments/${assignmentId}`, data);
    },
    onSuccess: (_, { assignmentId }) => {
      queryClient.invalidateQueries({ queryKey: ["test-assignments"] });
      queryClient.invalidateQueries({
        queryKey: ["test-assignments", assignmentId],
      });
    },
  });
};

export const useDeleteTestAssignment = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (assignmentId: string): Promise<void> => {
      return apiClient.delete(`/tests/assignments/${assignmentId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["test-assignments"] });
    },
  });
};

export const useTestAssignments = (params?: { vk_id?: string }) => {
  return useQuery({
    queryKey: ["test-assignments", params],
    queryFn: async (): Promise<VKTestAssignmentResponse[]> => {
      return apiClient.get("/tests/assignments", params);
    },
  });
};

export const useTestAssignment = (assignmentId: string) => {
  return useQuery({
    queryKey: ["test-assignments", assignmentId],
    queryFn: async (): Promise<VKTestAssignmentResponse> => {
      return apiClient.get(`/tests/assignments/${assignmentId}`);
    },
    enabled: !!assignmentId,
  });
};

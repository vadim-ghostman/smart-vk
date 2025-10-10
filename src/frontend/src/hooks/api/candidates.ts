import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../../lib/api";
import {
  CandidateResponse,
  CandidateCreateWithPerson,
  CandidateBulkCreate,
} from "../../types/api";

export const useCreateCandidate = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (
      data: CandidateCreateWithPerson,
    ): Promise<CandidateResponse> => {
      return apiClient.post("/candidates", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["candidates"] });
    },
  });
};

export const useCreateCandidatesBulk = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (
      data: CandidateBulkCreate,
    ): Promise<CandidateResponse[]> => {
      return apiClient.post("/candidates/bulk", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["candidates"] });
    },
  });
};

export const useDeleteCandidate = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (candidateId: string): Promise<void> => {
      return apiClient.delete(`/candidates/${candidateId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["candidates"] });
    },
  });
};

export const useCandidates = (params?: {
  vk_id?: string;
  skip?: number;
  limit?: number;
}) => {
  return useQuery({
    queryKey: ["candidates", params],
    queryFn: async (): Promise<CandidateResponse[]> => {
      return apiClient.get("/candidates", params);
    },
  });
};

export const useCandidate = (candidateId: string) => {
  return useQuery({
    queryKey: ["candidates", candidateId],
    queryFn: async (): Promise<CandidateResponse> => {
      return apiClient.get(`/candidates/${candidateId}`);
    },
    enabled: !!candidateId,
  });
};

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../../lib/api";
import {
  CandidateTestAttemptResponse,
  CandidateTestAttemptWithResponses,
  CandidateTestAttemptStart,
  CandidateTestAttemptSubmit,
  TestSessionInfo,
} from "../../types/api";

export const useStartTestForCandidate = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      candidateId,
      data,
    }: {
      candidateId: string;
      data: CandidateTestAttemptStart;
    }): Promise<CandidateTestAttemptResponse> => {
      return apiClient.post(`/attempts/${candidateId}/start`, data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["test-attempts"] });
    },
  });
};

export const useSubmitTestAttempt = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      attemptId,
      data,
    }: {
      attemptId: string;
      data: CandidateTestAttemptSubmit;
    }): Promise<CandidateTestAttemptWithResponses> => {
      return apiClient.post(`/attempts/${attemptId}/submit`, data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["test-attempts"] });
    },
  });
};

export const useTestAttempt = (attemptId: string) => {
  return useQuery({
    queryKey: ["test-attempts", attemptId],
    queryFn: async (): Promise<CandidateTestAttemptWithResponses> => {
      return apiClient.get(`/attempts/${attemptId}`);
    },
    enabled: !!attemptId,
  });
};

export const useCandidateAttempts = (candidateId: string) => {
  return useQuery({
    queryKey: ["test-attempts", "candidate", candidateId],
    queryFn: async (): Promise<CandidateTestAttemptResponse[]> => {
      return apiClient.get(`/attempts/candidate/${candidateId}`);
    },
    enabled: !!candidateId,
  });
};

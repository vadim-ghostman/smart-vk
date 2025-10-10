import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../../lib/api";
import {
  VKEvaluationCriterionResponse,
  VKEvaluationCriterionCreate,
  VKEvaluationCriterionUpdate,
  CommissionScoreResponse,
  CommissionScoreCreate,
  CommissionScoreUpdate,
  CandidateEvaluationSummary,
} from "../../types/api";

export const useCreateEvaluationCriterion = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (
      data: VKEvaluationCriterionCreate,
    ): Promise<VKEvaluationCriterionResponse> => {
      return apiClient.post("/evaluations/criteria", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["evaluation-criteria"] });
    },
  });
};

export const useUpdateEvaluationCriterion = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      criterionId,
      data,
    }: {
      criterionId: string;
      data: VKEvaluationCriterionUpdate;
    }): Promise<VKEvaluationCriterionResponse> => {
      return apiClient.patch(`/evaluations/criteria/${criterionId}`, data);
    },
    onSuccess: (_, { criterionId }) => {
      queryClient.invalidateQueries({ queryKey: ["evaluation-criteria"] });
      queryClient.invalidateQueries({
        queryKey: ["evaluation-criteria", criterionId],
      });
    },
  });
};

export const useCreateCommissionScore = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (
      data: CommissionScoreCreate,
    ): Promise<CommissionScoreResponse> => {
      return apiClient.post("/evaluations/scores", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["commission-scores"] });
    },
  });
};

export const useUpdateCommissionScore = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      scoreId,
      data,
    }: {
      scoreId: string;
      data: CommissionScoreUpdate;
    }): Promise<CommissionScoreResponse> => {
      return apiClient.patch(`/evaluations/scores/${scoreId}`, data);
    },
    onSuccess: (_, { scoreId }) => {
      queryClient.invalidateQueries({ queryKey: ["commission-scores"] });
      queryClient.invalidateQueries({
        queryKey: ["commission-scores", scoreId],
      });
    },
  });
};

export const useEvaluationCriteria = (vkId: string) => {
  return useQuery({
    queryKey: ["evaluation-criteria", vkId],
    queryFn: async (): Promise<VKEvaluationCriterionResponse[]> => {
      return apiClient.get("/evaluations/criteria", { vk_id: vkId });
    },
    enabled: !!vkId,
  });
};

export const useCommissionScores = (params?: {
  vk_id?: string;
  candidate_id?: string;
}) => {
  return useQuery({
    queryKey: ["commission-scores", params],
    queryFn: async (): Promise<CommissionScoreResponse[]> => {
      return apiClient.get("/evaluations/scores", params);
    },
  });
};

export const useVKEvaluationSummary = (vkId: string) => {
  return useQuery({
    queryKey: ["evaluation-summary", vkId],
    queryFn: async (): Promise<CandidateEvaluationSummary[]> => {
      return apiClient.get(`/evaluations/vk/${vkId}/summary`);
    },
    enabled: !!vkId,
  });
};

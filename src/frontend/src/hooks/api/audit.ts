import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../lib/api";
import { AuditLogResponse, AuditLogFilter } from "../../types/api";

export const useAuditLogs = (params?: AuditLogFilter) => {
  return useQuery({
    queryKey: ["audit-logs", params],
    queryFn: async (): Promise<AuditLogResponse[]> => {
      return apiClient.get("/audit", params);
    },
  });
};

export const useOrganizationAuditLogs = (
  organizationId: string,
  params?: {
    offset?: number;
    limit?: number;
  },
) => {
  return useQuery({
    queryKey: ["audit-logs", "organization", organizationId, params],
    queryFn: async (): Promise<AuditLogResponse[]> => {
      return apiClient.get(`/audit/organization/${organizationId}`, params);
    },
    enabled: !!organizationId,
  });
};

export const useUserAuditLogs = (
  userId: string,
  params?: {
    offset?: number;
    limit?: number;
  },
) => {
  return useQuery({
    queryKey: ["audit-logs", "user", userId, params],
    queryFn: async (): Promise<AuditLogResponse[]> => {
      return apiClient.get(`/audit/user/${userId}`, params);
    },
    enabled: !!userId,
  });
};

export const useEntityAuditLogs = (
  entityType: string,
  entityId: string,
  params?: {
    offset?: number;
    limit?: number;
  },
) => {
  return useQuery({
    queryKey: ["audit-logs", "entity", entityType, entityId, params],
    queryFn: async (): Promise<AuditLogResponse[]> => {
      return apiClient.get(`/audit/entity/${entityType}/${entityId}`, params);
    },
    enabled: !!entityType && !!entityId,
  });
};

export const useRecentAuditLogs = (limit: number = 10) => {
  return useQuery({
    queryKey: ["audit-logs", "recent", limit],
    queryFn: async (): Promise<AuditLogResponse[]> => {
      return apiClient.get("/audit", { limit, offset: 0 });
    },
    enabled: true,
    retry: 1,
    staleTime: 0, // Force fresh data
  });
};

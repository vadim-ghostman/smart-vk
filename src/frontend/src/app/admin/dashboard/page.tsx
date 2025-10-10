"use client";

import React from "react";
import {
  Users,
  TestTube,
  FileText,
  Clock,
  CheckCircle,
  Activity,
  Building2,
  UserCheck,
  BarChart3,
} from "lucide-react";
import { Badge } from "../../../components/ui/Badge";
import { Button } from "../../../components/ui/Button";
import { useVKs, useTestBanks, useCandidates } from "../../../hooks/api";
import { useUsersWithRoles } from "../../../hooks/api/users-with-roles";
import { useRecentAuditLogs } from "../../../hooks/api/audit";
import { useOrganizations } from "../../../hooks/api/organizations";
import { useCommissionScores } from "../../../hooks/api/evaluations";
import { LoadingSpinner } from "../../../components/LoadingSpinner";

const DashboardCard = ({
  children,
  className = "",
  hoverColor = "hover:border-gray-300",
}: {
  children: React.ReactNode;
  className?: string;
  hoverColor?: string;
}) => (
  <div
    className={`bg-white border border-gray-200 ${hoverColor} transition-colors duration-200 rounded-lg ${className}`}
  >
    {children}
  </div>
);

const DashboardCardContent = ({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) => <div className={`p-6 ${className}`}>{children}</div>;

const DashboardCardHeader = ({
  title,
  children,
}: {
  title: string;
  children?: React.ReactNode;
}) => (
  <div className="px-6 py-4 border-b border-gray-200">
    <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
    {children}
  </div>
);

export default function AdminDashboardPage() {
  const { data: users, isLoading: usersLoading } = useUsersWithRoles();
  const { data: vks, isLoading: vksLoading } = useVKs();
  const { data: testBanks, isLoading: testsLoading } = useTestBanks();
  const { data: candidates, isLoading: candidatesLoading } = useCandidates();
  const { data: organizations, isLoading: orgsLoading } = useOrganizations();
  const { data: commissionScores, isLoading: scoresLoading } =
    useCommissionScores();
  const {
    data: auditLogs,
    isLoading: auditLoading,
    error: auditError,
  } = useRecentAuditLogs(10);

  const isLoading =
    usersLoading ||
    vksLoading ||
    testsLoading ||
    candidatesLoading ||
    orgsLoading ||
    scoresLoading;

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Admin Dashboard
            </h1>
            <p className="text-gray-600">
              Prehľad systému a rýchly prístup k funkciám
            </p>
          </div>
        </div>
        <LoadingSpinner />
      </div>
    );
  }

  const now = new Date();
  const activeVKs =
    vks?.filter(
      (vk) =>
        vk.start_date &&
        vk.end_date &&
        new Date(vk.start_date) <= now &&
        new Date(vk.end_date) >= now,
    ) || [];

  const upcomingVKs =
    vks?.filter((vk) => vk.start_date && new Date(vk.start_date) > now) || [];

  const completedVKs =
    vks?.filter((vk) => vk.end_date && new Date(vk.end_date) < now) || [];

  const activeUsers = users?.filter((user) => user.status === "active") || [];
  const adminUsers =
    users?.filter((user) =>
      user.roles?.some(
        (role: any) =>
          role.role?.name === "admin" || role.role?.name === "super_admin",
      ),
    ) || [];

  const approvedTests =
    testBanks?.filter((test) => test.status === "approved") || [];
  const draftTests = testBanks?.filter((test) => test.status === "draft") || [];

  const totalCandidates = candidates?.length || 0;
  const candidatesByVK =
    candidates?.reduce((acc: any, candidate) => {
      const vkId = candidate.vk_id;
      acc[vkId] = (acc[vkId] || 0) + 1;
      return acc;
    }, {}) || {};

  const totalOrganizations = organizations?.length || 0;
  const totalCommissionScores = commissionScores?.length || 0;

  const stats = {
    totalVKs: vks?.length || 0,
    activeVKs: activeVKs.length,
    upcomingVKs: upcomingVKs.length,
    completedVKs: completedVKs.length,
    totalUsers: users?.length || 0,
    activeUsers: activeUsers.length,
    adminUsers: adminUsers.length,
    totalOrganizations: totalOrganizations,
    approvedTests: approvedTests.length,
    draftTests: draftTests.length,
    totalCandidates: totalCandidates,
    totalCommissionScores: totalCommissionScores,
  };

  const formatAuditLog = (log: any) => {
    const getActionMessage = (action: string, entityType: string) => {
      switch (action) {
        case "create":
          switch (entityType) {
            case "user":
              return "Nový používateľ vytvorený";
            case "vk":
              return "Nové VK vytvorené";
            case "test_bank":
              return "Nový test vytvorený";
            case "candidate":
              return "Nový kandidát registrovaný";
            default:
              return `${entityType} vytvorený`;
          }
        case "update":
          switch (entityType) {
            case "user":
              return "Používateľ aktualizovaný";
            case "vk":
              return "VK aktualizované";
            case "test_bank":
              return "Test aktualizovaný";
            default:
              return `${entityType} aktualizovaný`;
          }
        case "delete":
          switch (entityType) {
            case "user":
              return "Používateľ odstránený";
            case "vk":
              return "VK odstránené";
            case "test_bank":
              return "Test odstránený";
            default:
              return `${entityType} odstránený`;
          }
        case "login":
          return "Prihlásenie do systému";
        case "logout":
          return "Odhlásenie zo systému";
        case "test_completed":
          return "Test dokončený";
        case "test_started":
          return "Test spustený";
        default:
          return action;
      }
    };

    const getStatusColor = (action: string) => {
      switch (action) {
        case "create":
        case "login":
        case "test_completed":
          return "success";
        case "update":
          return "info";
        case "delete":
        case "logout":
          return "warning";
        default:
          return "info";
      }
    };

    const formatTimeAgo = (dateString: string) => {
      const now = new Date();
      const logDate = new Date(dateString);
      const diffInMinutes = Math.floor(
        (now.getTime() - logDate.getTime()) / (1000 * 60),
      );

      if (diffInMinutes < 1) return "Práve teraz";
      if (diffInMinutes < 60) return `Pred ${diffInMinutes} minútami`;

      const diffInHours = Math.floor(diffInMinutes / 60);
      if (diffInHours < 24) return `Pred ${diffInHours} hodinami`;

      const diffInDays = Math.floor(diffInHours / 24);
      return `Pred ${diffInDays} dňami`;
    };

    return {
      id: log.id,
      type: log.action,
      message: getActionMessage(log.action, log.entity_type),
      user: log.user_id ? `Používateľ ${log.user_id.slice(0, 8)}` : "Systém",
      time: formatTimeAgo(log.created_at),
      status: getStatusColor(log.action),
    };
  };

  const recentActivity = auditLogs?.map(formatAuditLog) || [];

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-teal-600 to-cyan-600 bg-clip-text text-transparent">
            Admin Dashboard
          </h1>
          <p className="text-gray-600 mt-2">
            Prehľad systému a rýchly prístup k funkciám
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <Badge
            variant="info"
            className="text-sm bg-teal-100 text-teal-800 border-teal-200"
          >
            <Activity className="w-3 h-3 mr-1" />
            Systém aktívny
          </Badge>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        <DashboardCard hoverColor="hover:border-blue-300">
          <DashboardCardContent>
            <div className="flex items-center backdrop-blur-sm bg-white/70 rounded-xl p-4 border border-white/20">
              <div className="p-3 bg-blue-100 rounded-lg border border-blue-200">
                <FileText className="w-6 h-6 text-blue-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Celkové VK</p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.totalVKs}
                </p>
              </div>
            </div>
          </DashboardCardContent>
        </DashboardCard>

        <DashboardCard hoverColor="hover:border-green-300">
          <DashboardCardContent>
            <div className="flex items-center backdrop-blur-sm bg-white/70 rounded-xl p-4 border border-white/20">
              <div className="p-3 bg-green-100 rounded-lg border border-green-200">
                <CheckCircle className="w-6 h-6 text-green-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Aktívne VK</p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.activeVKs}
                </p>
              </div>
            </div>
          </DashboardCardContent>
        </DashboardCard>

        <DashboardCard hoverColor="hover:border-purple-300">
          <DashboardCardContent>
            <div className="flex items-center backdrop-blur-sm bg-white/70 rounded-xl p-4 border border-white/20">
              <div className="p-3 bg-purple-100 rounded-lg border border-purple-200">
                <Users className="w-6 h-6 text-purple-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">
                  Aktívni používatelia
                </p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.activeUsers}
                </p>
              </div>
            </div>
          </DashboardCardContent>
        </DashboardCard>

        <DashboardCard hoverColor="hover:border-orange-300">
          <DashboardCardContent>
            <div className="flex items-center backdrop-blur-sm bg-white/70 rounded-xl p-4 border border-white/20">
              <div className="p-3 bg-orange-100 rounded-lg border border-orange-200">
                <TestTube className="w-6 h-6 text-orange-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">
                  Schválené testy
                </p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.approvedTests}
                </p>
              </div>
            </div>
          </DashboardCardContent>
        </DashboardCard>

        <DashboardCard hoverColor="hover:border-emerald-300">
          <DashboardCardContent>
            <div className="flex items-center backdrop-blur-sm bg-white/70 rounded-xl p-4 border border-white/20">
              <div className="p-3 bg-emerald-100 rounded-lg border border-emerald-200">
                <UserCheck className="w-6 h-6 text-emerald-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Kandidáti</p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.totalCandidates}
                </p>
              </div>
            </div>
          </DashboardCardContent>
        </DashboardCard>

        <DashboardCard hoverColor="hover:border-indigo-300">
          <DashboardCardContent>
            <div className="flex items-center backdrop-blur-sm bg-white/70 rounded-xl p-4 border border-white/20">
              <div className="p-3 bg-indigo-100 rounded-lg border border-indigo-200">
                <Building2 className="w-6 h-6 text-indigo-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Organizácie</p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.totalOrganizations}
                </p>
              </div>
            </div>
          </DashboardCardContent>
        </DashboardCard>

        <DashboardCard hoverColor="hover:border-yellow-300">
          <DashboardCardContent>
            <div className="flex items-center backdrop-blur-sm bg-white/70 rounded-xl p-4 border border-white/20">
              <div className="p-3 bg-yellow-100 rounded-lg border border-yellow-200">
                <Clock className="w-6 h-6 text-yellow-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Čakajúce VK</p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.upcomingVKs}
                </p>
              </div>
            </div>
          </DashboardCardContent>
        </DashboardCard>

        <DashboardCard hoverColor="hover:border-red-300">
          <DashboardCardContent>
            <div className="flex items-center backdrop-blur-sm bg-white/70 rounded-xl p-4 border border-white/20">
              <div className="p-3 bg-red-100 rounded-lg border border-red-200">
                <BarChart3 className="w-6 h-6 text-red-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Hodnotenia</p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.totalCommissionScores}
                </p>
              </div>
            </div>
          </DashboardCardContent>
        </DashboardCard>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <DashboardCard>
          <DashboardCardHeader title="Nedávna aktivita" />
          <DashboardCardContent>
            {auditLoading ? (
              <div className="flex items-center justify-center py-8">
                <LoadingSpinner />
              </div>
            ) : auditError ? (
              <div className="text-center py-8">
                <p className="text-sm text-red-600">
                  Chyba pri načítavaní aktivity
                </p>
              </div>
            ) : recentActivity.length === 0 ? (
              <div className="text-center py-8">
                <p className="text-sm text-gray-500">Žiadna nedávna aktivita</p>
              </div>
            ) : (
              <div className="space-y-4">
                {recentActivity.map((activity) => (
                  <div
                    key={activity.id}
                    className="flex items-start space-x-3 p-3 rounded-lg border border-gray-100 hover:border-gray-200 transition-colors duration-200"
                  >
                    <div
                      className={`flex-shrink-0 w-2 h-2 rounded-full mt-2 ${
                        activity.status === "success"
                          ? "bg-green-400"
                          : activity.status === "warning"
                            ? "bg-yellow-400"
                            : "bg-blue-400"
                      }`}
                    />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm text-gray-900">
                        {activity.message}
                      </p>
                      <p className="text-xs text-gray-500">
                        {activity.user} • {activity.time}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            )}
            <div className="mt-4">
              <Button
                variant="outline"
                size="sm"
                className="w-full border border-gray-200 hover:border-gray-300"
              >
                Zobraziť všetku aktivitu
              </Button>
            </div>
          </DashboardCardContent>
        </DashboardCard>

        <DashboardCard>
          <DashboardCardHeader title="Prehľad VK" />
          <DashboardCardContent>
            <div className="space-y-4">
              <div className="flex justify-between items-center p-3 rounded-lg border border-gray-100">
                <span className="text-sm font-medium text-gray-600">
                  Aktívne VK
                </span>
                <span className="text-lg font-bold text-green-600">
                  {stats.activeVKs}
                </span>
              </div>
              <div className="flex justify-between items-center p-3 rounded-lg border border-gray-100">
                <span className="text-sm font-medium text-gray-600">
                  Čakajúce VK
                </span>
                <span className="text-lg font-bold text-yellow-600">
                  {stats.upcomingVKs}
                </span>
              </div>
              <div className="flex justify-between items-center p-3 rounded-lg border border-gray-100">
                <span className="text-sm font-medium text-gray-600">
                  Dokončené VK
                </span>
                <span className="text-lg font-bold text-blue-600">
                  {stats.completedVKs}
                </span>
              </div>
            </div>
          </DashboardCardContent>
        </DashboardCard>
      </div>

      <DashboardCard>
        <DashboardCardHeader title="Štatistiky testov" />
        <DashboardCardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="text-center p-4 rounded-lg border border-gray-100">
              <div className="text-2xl font-bold text-blue-600">
                {stats.approvedTests}
              </div>
              <div className="text-sm text-gray-600">Schválené testy</div>
            </div>
            <div className="text-center p-4 rounded-lg border border-gray-100">
              <div className="text-2xl font-bold text-orange-600">
                {stats.draftTests}
              </div>
              <div className="text-sm text-gray-600">Návrhy testov</div>
            </div>
            <div className="text-center p-4 rounded-lg border border-gray-100">
              <div className="text-2xl font-bold text-green-600">
                {stats.totalCandidates}
              </div>
              <div className="text-sm text-gray-600">
                Registrovaní kandidáti
              </div>
            </div>
          </div>
        </DashboardCardContent>
      </DashboardCard>
    </div>
  );
}

"use client";

import React from "react";
import {
  Users,
  TestTube,
  FileText,
  Monitor,
  Clock,
  CheckCircle,
  TrendingUp,
  Activity,
} from "lucide-react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Badge } from "../../../components/ui/Badge";
import { Button } from "../../../components/ui/Button";

export default function AdminDashboardPage() {
  const stats = {
    totalVKs: 12,
    activeVKs: 8,
    totalUsers: 156,
    activeTests: 24,
    completedTests: 89,
    pendingEvaluations: 5,
  };

  const recentActivity = [
    {
      id: 1,
      type: "test_completed",
      message: "Test dokončený - VK/2025/001",
      user: "Ján Novák",
      time: "2 minútami",
      status: "success",
    },
    {
      id: 2,
      type: "user_registered",
      message: "Nový používateľ registrovaný",
      user: "Mária Svobodová",
      time: "15 minútami",
      status: "info",
    },
    {
      id: 3,
      type: "evaluation_pending",
      message: "Čaká na hodnotenie - VK/2025/002",
      user: "Peter Kováč",
      time: "1 hodinou",
      status: "warning",
    },
  ];

  const quickActions = [
    {
      title: "Vytvoriť nové VK",
      description: "Spustiť nové výberové konanie",
      icon: FileText,
      href: "/admin/vk/new",
      color: "bg-blue-500",
    },
    {
      title: "Správa používateľov",
      description: "Pridať alebo upraviť používateľov",
      icon: Users,
      href: "/admin/users",
      color: "bg-green-500",
    },
    {
      title: "Knižnica testov",
      description: "Spravovať testy a otázky",
      icon: TestTube,
      href: "/admin/tests",
      color: "bg-purple-500",
    },
    {
      title: "Živé monitorovanie",
      description: "Sledovať prebiehajúce testy",
      icon: Monitor,
      href: "/admin/monitoring",
      color: "bg-orange-500",
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
          <p className="text-gray-600">
            Prehľad systému a rýchly prístup k funkciám
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <Badge variant="info" className="text-sm">
            <Activity className="w-3 h-3 mr-1" />
            Systém aktívny
          </Badge>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <div className="p-2 bg-blue-100 rounded-lg">
                <FileText className="w-6 h-6 text-blue-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Celkové VK</p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.totalVKs}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <div className="p-2 bg-green-100 rounded-lg">
                <CheckCircle className="w-6 h-6 text-green-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Aktívne VK</p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.activeVKs}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <div className="p-2 bg-purple-100 rounded-lg">
                <Users className="w-6 h-6 text-purple-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">
                  Používatelia
                </p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.totalUsers}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <div className="p-2 bg-orange-100 rounded-lg">
                <TestTube className="w-6 h-6 text-orange-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">
                  Aktívne testy
                </p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.activeTests}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <div className="p-2 bg-green-100 rounded-lg">
                <TrendingUp className="w-6 h-6 text-green-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Dokončené</p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.completedTests}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center">
              <div className="p-2 bg-yellow-100 rounded-lg">
                <Clock className="w-6 h-6 text-yellow-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Čakajúce</p>
                <p className="text-2xl font-bold text-gray-900">
                  {stats.pendingEvaluations}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader title="Rýchle akcie" />
          <CardContent>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {quickActions.map((action, index) => (
                <Button
                  key={index}
                  variant="outline"
                  className="h-auto p-4 flex flex-col items-start text-left"
                  onClick={() => (window.location.href = action.href)}
                >
                  <div className="flex items-center w-full">
                    <div className={`p-2 rounded-lg ${action.color} mr-3`}>
                      <action.icon className="w-5 h-5 text-white" />
                    </div>
                    <div className="flex-1">
                      <h3 className="font-medium text-gray-900">
                        {action.title}
                      </h3>
                      <p className="text-sm text-gray-600">
                        {action.description}
                      </p>
                    </div>
                  </div>
                </Button>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader title="Nedávna aktivita" />
          <CardContent>
            <div className="space-y-4">
              {recentActivity.map((activity) => (
                <div key={activity.id} className="flex items-start space-x-3">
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
                    <p className="text-sm text-gray-900">{activity.message}</p>
                    <p className="text-xs text-gray-500">
                      {activity.user} • {activity.time}
                    </p>
                  </div>
                </div>
              ))}
            </div>
            <div className="mt-4">
              <Button variant="outline" size="sm" className="w-full">
                Zobraziť všetku aktivitu
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader title="Stav systému" />
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="flex items-center space-x-3">
              <div className="w-3 h-3 bg-green-400 rounded-full"></div>
              <span className="text-sm text-gray-600">Databáza</span>
              <Badge variant="success">Online</Badge>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-3 h-3 bg-green-400 rounded-full"></div>
              <span className="text-sm text-gray-600">API</span>
              <Badge variant="success">Funkčné</Badge>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-3 h-3 bg-yellow-400 rounded-full"></div>
              <span className="text-sm text-gray-600">Backup</span>
              <Badge variant="warning">V priebehu</Badge>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

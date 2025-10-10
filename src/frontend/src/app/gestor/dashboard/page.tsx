"use client";

import React from "react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Badge } from "../../../components/ui/Badge";
import { Button } from "../../../components/ui/Button";
import {
  Users,
  FileText,
  Clock,
  CheckCircle,
  AlertCircle,
  Plus,
  BarChart3,
  Settings,
} from "lucide-react";

export default function GestorDashboardPage() {
  const mockStats = {
    totalTests: 12,
    pendingApprovals: 3,
    activeTests: 5,
    completedTests: 4,
    averageScore: 78.5,
    totalCandidates: 45,
  };

  const mockRecentTests = [
    {
      id: "1",
      title: "Test z programovania - JavaScript",
      status: "pending_approval",
      createdBy: "Ján Novák",
      createdAt: new Date("2024-01-15"),
      questions: 15,
      duration: 60,
      candidates: 8,
    },
    {
      id: "2",
      title: "Test z databázových systémov",
      status: "active",
      createdBy: "Mária Svobodová",
      createdAt: new Date("2024-01-10"),
      questions: 20,
      duration: 90,
      candidates: 12,
    },
    {
      id: "3",
      title: "Test z algoritmov a dátových štruktúr",
      status: "completed",
      createdBy: "Peter Kováč",
      createdAt: new Date("2024-01-05"),
      questions: 25,
      duration: 120,
      candidates: 15,
    },
  ];

  const mockApprovalQueue = [
    {
      id: "1",
      testTitle: "Test z programovania - Python",
      createdBy: "Anna Nováková",
      submittedAt: new Date("2024-01-20"),
      questions: 18,
      duration: 75,
      priority: "high",
    },
    {
      id: "2",
      testTitle: "Test z bezpečnosti IT",
      createdBy: "Tomáš Hruška",
      submittedAt: new Date("2024-01-19"),
      questions: 12,
      duration: 45,
      priority: "medium",
    },
    {
      id: "3",
      testTitle: "Test z projektového manažmentu",
      createdBy: "Eva Kratochvílová",
      submittedAt: new Date("2024-01-18"),
      questions: 22,
      duration: 90,
      priority: "low",
    },
  ];

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "pending_approval":
        return <Badge variant="warning">Čaká na schválenie</Badge>;
      case "active":
        return <Badge variant="success">Aktívny</Badge>;
      case "completed":
        return <Badge variant="info">Dokončený</Badge>;
      default:
        return <Badge variant="outline">{status}</Badge>;
    }
  };

  const getPriorityBadge = (priority: string) => {
    switch (priority) {
      case "high":
        return <Badge variant="error">Vysoká</Badge>;
      case "medium":
        return <Badge variant="warning">Stredná</Badge>;
      case "low":
        return <Badge variant="info">Nízka</Badge>;
      default:
        return <Badge variant="outline">{priority}</Badge>;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard - Gestor</h1>
        <div className="flex gap-2">
          <Button variant="outline" size="sm">
            <Settings className="w-4 h-4 mr-2" />
            Nastavenia
          </Button>
          <Button size="sm">
            <Plus className="w-4 h-4 mr-2" />
            Nový test
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Celkový počet testov</h3>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{mockStats.totalTests}</div>
            <p className="text-xs text-muted-foreground">
              +2 oproti minulému mesiacu
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Čakajúce na schválenie</h3>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-orange-600">
              {mockStats.pendingApprovals}
            </div>
            <p className="text-xs text-muted-foreground">
              Vyžaduje vašu pozornosť
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Aktívne testy</h3>
            <CheckCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              {mockStats.activeTests}
            </div>
            <p className="text-xs text-muted-foreground">
              Momentálne prebiehajú
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Dokončené testy</h3>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{mockStats.completedTests}</div>
            <p className="text-xs text-muted-foreground">Tento mesiac</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Priemerné skóre</h3>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{mockStats.averageScore}%</div>
            <p className="text-xs text-muted-foreground">Zo všetkých testov</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Celkový počet kandidátov</h3>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {mockStats.totalCandidates}
            </div>
            <p className="text-xs text-muted-foreground">Aktívni kandidáti</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <h3 className="text-lg font-semibold">Nedávne testy</h3>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {mockRecentTests.map((test) => (
                <div
                  key={test.id}
                  className="flex items-center justify-between p-4 border rounded-lg"
                >
                  <div className="space-y-1">
                    <h4 className="font-medium">{test.title}</h4>
                    <p className="text-sm text-gray-600">
                      Vytvoril: {test.createdBy} • {test.questions} otázok •{" "}
                      {test.duration} min
                    </p>
                    <p className="text-xs text-gray-500">
                      {test.candidates} kandidátov
                    </p>
                  </div>
                  <div className="flex flex-col items-end space-y-2">
                    {getStatusBadge(test.status)}
                    <Button variant="outline" size="sm">
                      Zobraziť
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <h3 className="text-lg font-semibold flex items-center gap-2">
              <AlertCircle className="w-5 h-5 text-orange-500" />
              Fronta na schválenie
            </h3>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {mockApprovalQueue.map((item) => (
                <div
                  key={item.id}
                  className="flex items-center justify-between p-4 border rounded-lg"
                >
                  <div className="space-y-1">
                    <h4 className="font-medium">{item.testTitle}</h4>
                    <p className="text-sm text-gray-600">
                      Vytvoril: {item.createdBy} • {item.questions} otázok •{" "}
                      {item.duration} min
                    </p>
                    <p className="text-xs text-gray-500">
                      Odoslané: {item.submittedAt.toLocaleDateString("sk-SK")}
                    </p>
                  </div>
                  <div className="flex flex-col items-end space-y-2">
                    {getPriorityBadge(item.priority)}
                    <div className="flex gap-1">
                      <Button variant="outline" size="sm">
                        Schváliť
                      </Button>
                      <Button variant="outline" size="sm">
                        Upraviť
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

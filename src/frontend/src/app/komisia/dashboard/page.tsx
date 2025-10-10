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
  BarChart3,
  Star,
  TrendingUp,
  Calendar,
} from "lucide-react";

export default function KomisiaDashboardPage() {
  const mockStats = {
    totalCandidates: 45,
    evaluatedCandidates: 32,
    pendingEvaluations: 13,
    averageScore: 78.5,
    completedEvaluations: 28,
    activeEvaluations: 4,
  };

  const mockRecentEvaluations = [
    {
      id: "1",
      candidateName: "Ján Novák",
      position: "IT špecialista",
      score: 85,
      status: "completed",
      evaluatedAt: new Date("2024-01-20"),
      evaluators: ["Anna Kováčová", "Peter Svoboda"],
      comments: 3,
    },
    {
      id: "2",
      candidateName: "Mária Svobodová",
      position: "IT špecialista",
      score: 72,
      status: "in_progress",
      evaluatedAt: new Date("2024-01-19"),
      evaluators: ["Anna Kováčová", "Peter Svoboda", "Tomáš Hruška"],
      comments: 1,
    },
    {
      id: "3",
      candidateName: "Peter Kováč",
      position: "IT špecialista",
      score: 91,
      status: "completed",
      evaluatedAt: new Date("2024-01-18"),
      evaluators: ["Anna Kováčová", "Peter Svoboda"],
      comments: 5,
    },
  ];

  const mockUpcomingEvaluations = [
    {
      id: "1",
      candidateName: "Eva Kratochvílová",
      position: "IT špecialista",
      scheduledDate: new Date("2024-01-25"),
      evaluators: ["Anna Kováčová", "Peter Svoboda"],
      priority: "high",
    },
    {
      id: "2",
      candidateName: "Tomáš Hruška",
      position: "IT špecialista",
      scheduledDate: new Date("2024-01-26"),
      evaluators: ["Anna Kováčová", "Peter Svoboda", "Tomáš Hruška"],
      priority: "medium",
    },
  ];

  const mockTopCandidates = [
    {
      id: "1",
      name: "Peter Kováč",
      score: 91,
      position: "IT špecialista",
      testScore: 88,
      interviewScore: 94,
      totalScore: 91,
    },
    {
      id: "2",
      name: "Ján Novák",
      score: 85,
      position: "IT špecialista",
      testScore: 82,
      interviewScore: 88,
      totalScore: 85,
    },
    {
      id: "3",
      name: "Mária Svobodová",
      score: 78,
      position: "IT špecialista",
      testScore: 75,
      interviewScore: 81,
      totalScore: 78,
    },
  ];

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "completed":
        return <Badge variant="success">Dokončené</Badge>;
      case "in_progress":
        return <Badge variant="warning">Prebieha</Badge>;
      case "pending":
        return <Badge variant="info">Čaká</Badge>;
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
        <h1 className="text-3xl font-bold text-gray-900">
          Dashboard - Komisia
        </h1>
        <div className="flex gap-2">
          <Button variant="outline" size="sm">
            <BarChart3 className="w-4 h-4 mr-2" />
            Reporty
          </Button>
          <Button size="sm">
            <Users className="w-4 h-4 mr-2" />
            Nové hodnotenie
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Celkový počet kandidátov</h3>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {mockStats.totalCandidates}
            </div>
            <p className="text-xs text-muted-foreground">
              +5 oproti minulému týždňu
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Hodnotení kandidáti</h3>
            <CheckCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              {mockStats.evaluatedCandidates}
            </div>
            <p className="text-xs text-muted-foreground">
              {Math.round(
                (mockStats.evaluatedCandidates / mockStats.totalCandidates) *
                  100,
              )}
              % z celku
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Čakajúce hodnotenia</h3>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-orange-600">
              {mockStats.pendingEvaluations}
            </div>
            <p className="text-xs text-muted-foreground">Vyžaduje pozornosť</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Priemerné skóre</h3>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{mockStats.averageScore}%</div>
            <p className="text-xs text-muted-foreground">
              <TrendingUp className="w-3 h-3 inline mr-1" />
              +2.3% oproti minulému mesiaci
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Dokončené hodnotenia</h3>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {mockStats.completedEvaluations}
            </div>
            <p className="text-xs text-muted-foreground">Tento mesiac</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <h3 className="text-sm font-medium">Aktívne hodnotenia</h3>
            <AlertCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-600">
              {mockStats.activeEvaluations}
            </div>
            <p className="text-xs text-muted-foreground">
              Momentálne prebiehajú
            </p>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <h3 className="text-lg font-semibold">Nedávne hodnotenia</h3>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {mockRecentEvaluations.map((evaluation) => (
                <div
                  key={evaluation.id}
                  className="flex items-center justify-between p-4 border rounded-lg"
                >
                  <div className="space-y-1">
                    <h4 className="font-medium">{evaluation.candidateName}</h4>
                    <p className="text-sm text-gray-600">
                      {evaluation.position}
                    </p>
                    <p className="text-xs text-gray-500">
                      Hodnotitelia: {evaluation.evaluators.join(", ")}
                    </p>
                    <p className="text-xs text-gray-500">
                      {evaluation.comments} komentárov
                    </p>
                  </div>
                  <div className="flex flex-col items-end space-y-2">
                    <div className="text-right">
                      <div className="text-2xl font-bold text-green-600">
                        {evaluation.score}%
                      </div>
                      <div className="text-xs text-gray-500">
                        {evaluation.evaluatedAt.toLocaleDateString("sk-SK")}
                      </div>
                    </div>
                    {getStatusBadge(evaluation.status)}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <h3 className="text-lg font-semibold flex items-center gap-2">
              <Calendar className="w-5 h-5" />
              Nadchádzajúce hodnotenia
            </h3>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {mockUpcomingEvaluations.map((evaluation) => (
                <div
                  key={evaluation.id}
                  className="flex items-center justify-between p-4 border rounded-lg"
                >
                  <div className="space-y-1">
                    <h4 className="font-medium">{evaluation.candidateName}</h4>
                    <p className="text-sm text-gray-600">
                      {evaluation.position}
                    </p>
                    <p className="text-xs text-gray-500">
                      Hodnotitelia: {evaluation.evaluators.join(", ")}
                    </p>
                  </div>
                  <div className="flex flex-col items-end space-y-2">
                    <div className="text-right">
                      <div className="text-sm font-medium">
                        {evaluation.scheduledDate.toLocaleDateString("sk-SK")}
                      </div>
                    </div>
                    {getPriorityBadge(evaluation.priority)}
                    <Button variant="outline" size="sm">
                      Zobraziť
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <h3 className="text-lg font-semibold flex items-center gap-2">
            <Star className="w-5 h-5 text-yellow-500" />
            Najlepší kandidáti
          </h3>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {mockTopCandidates.map((candidate, index) => (
              <div
                key={candidate.id}
                className="flex items-center justify-between p-4 border rounded-lg"
              >
                <div className="flex items-center space-x-4">
                  <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                    <span className="text-sm font-bold text-blue-600">
                      #{index + 1}
                    </span>
                  </div>
                  <div>
                    <h4 className="font-medium">{candidate.name}</h4>
                    <p className="text-sm text-gray-600">
                      {candidate.position}
                    </p>
                    <div className="flex gap-4 text-xs text-gray-500 mt-1">
                      <span>Test: {candidate.testScore}%</span>
                      <span>Rozhovor: {candidate.interviewScore}%</span>
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-2xl font-bold text-green-600">
                    {candidate.totalScore}%
                  </div>
                  <div className="text-xs text-gray-500">Celkové skóre</div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

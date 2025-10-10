"use client";

import React from "react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Badge } from "../../../components/ui/Badge";
import { Button } from "../../../components/ui/Button";
import {
  FileText,
  Clock,
  CheckCircle,
  AlertCircle,
  Calendar,
  User,
  Star,
  Download,
  Upload,
  Eye,
} from "lucide-react";

export default function UchadzacDashboardPage() {
  const mockApplication = {
    id: "1",
    position: "IT špecialista",
    organization: "Ministerstvo vnútra SR",
    applicationDate: new Date("2024-01-15"),
    status: "test_assigned",
    testDeadline: new Date("2024-01-25"),
    interviewDate: new Date("2024-01-30"),
    documents: [
      {
        id: "1",
        name: "Životopis.pdf",
        type: "cv",
        uploadedAt: new Date("2024-01-15"),
      },
      {
        id: "2",
        name: "Motivačný list.pdf",
        type: "motivation",
        uploadedAt: new Date("2024-01-15"),
      },
      {
        id: "3",
        name: "Diplom.pdf",
        type: "diploma",
        uploadedAt: new Date("2024-01-16"),
      },
    ],
  };

  const mockTest = {
    id: "1",
    title: "Test z programovania - JavaScript",
    description:
      "Komplexný test pokrývajúci základy JavaScript programovania, OOP princípy a prácu s dátami",
    duration: 90,
    questions: 25,
    status: "assigned",
    deadline: new Date("2024-01-25"),
    instructions: [
      "Test má 25 otázok a trvá 90 minút",
      "Môžete použiť internet na vyhľadávanie informácií",
      "Test sa automaticky odosiela po uplynutí času",
      "Neopúšťajte stránku počas testu",
    ],
  };

  const mockTestResults = [
    {
      id: "1",
      testTitle: "Test z programovania - JavaScript",
      completedAt: new Date("2024-01-20"),
      score: 88,
      maxScore: 100,
      status: "completed",
      duration: 85,
      questions: 25,
      correctAnswers: 22,
    },
  ];

  const mockNotifications = [
    {
      id: "1",
      title: "Test priradený",
      message: "Bol vám priradený test z programovania. Termín: 25.1.2024",
      type: "info",
      date: new Date("2024-01-18"),
      isRead: false,
    },
    {
      id: "2",
      title: "Test dokončený",
      message: "Váš test bol úspešne dokončený. Skóre: 88/100",
      type: "success",
      date: new Date("2024-01-20"),
      isRead: true,
    },
    {
      id: "3",
      title: "Rozhovor naplánovaný",
      message: "Rozhovor je naplánovaný na 30.1.2024 o 10:00",
      type: "info",
      date: new Date("2024-01-22"),
      isRead: false,
    },
  ];

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "applied":
        return <Badge variant="info">Prijatá žiadosť</Badge>;
      case "test_assigned":
        return <Badge variant="warning">Test priradený</Badge>;
      case "test_completed":
        return <Badge variant="success">Test dokončený</Badge>;
      case "interview_scheduled":
        return <Badge variant="info">Rozhovor naplánovaný</Badge>;
      case "evaluated":
        return <Badge variant="success">Hodnotené</Badge>;
      case "rejected":
        return <Badge variant="error">Zamietnuté</Badge>;
      case "accepted":
        return <Badge variant="success">Prijaté</Badge>;
      default:
        return <Badge variant="outline">{status}</Badge>;
    }
  };

  const getNotificationIcon = (type: string) => {
    switch (type) {
      case "success":
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case "warning":
        return <AlertCircle className="w-5 h-5 text-yellow-500" />;
      case "error":
        return <AlertCircle className="w-5 h-5 text-red-500" />;
      default:
        return <FileText className="w-5 h-5 text-blue-500" />;
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 90) return "text-green-600";
    if (score >= 80) return "text-blue-600";
    if (score >= 70) return "text-yellow-600";
    return "text-red-600";
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Môj profil</h1>
        <div className="flex gap-2">
          <Button variant="outline" size="sm">
            <User className="w-4 h-4 mr-2" />
            Upraviť profil
          </Button>
        </div>
      </div>

      <Card>
        <CardHeader>
          <h3 className="text-lg font-semibold flex items-center gap-2">
            <FileText className="w-5 h-5" />
            Stav žiadosti
          </h3>
        </CardHeader>
        <CardContent>
          <div className="flex justify-between items-start">
            <div className="space-y-2">
              <h3 className="text-lg font-semibold">
                {mockApplication.position}
              </h3>
              <p className="text-gray-600">{mockApplication.organization}</p>
              <p className="text-sm text-gray-500">
                Žiadosť podaná:{" "}
                {mockApplication.applicationDate.toLocaleDateString("sk-SK")}
              </p>
            </div>
            <div className="text-right">
              {getStatusBadge(mockApplication.status)}
              <p className="text-sm text-gray-500 mt-2">
                Termín testu: {mockTest.deadline.toLocaleDateString("sk-SK")}
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {mockTest.status === "assigned" && (
        <Card>
          <CardHeader>
            <h3 className="text-lg font-semibold flex items-center gap-2">
              <Clock className="w-5 h-5" />
              Priradený test
            </h3>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div>
                <h3 className="text-lg font-semibold">{mockTest.title}</h3>
                <p className="text-gray-600">{mockTest.description}</p>
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center">
                  <p className="text-sm text-gray-600">Trvanie</p>
                  <p className="text-lg font-bold">{mockTest.duration} min</p>
                </div>
                <div className="text-center">
                  <p className="text-sm text-gray-600">Otázky</p>
                  <p className="text-lg font-bold">{mockTest.questions}</p>
                </div>
                <div className="text-center">
                  <p className="text-sm text-gray-600">Termín</p>
                  <p className="text-lg font-bold">
                    {mockTest.deadline.toLocaleDateString("sk-SK")}
                  </p>
                </div>
                <div className="text-center">
                  <p className="text-sm text-gray-600">Stav</p>
                  <p className="text-lg font-bold text-orange-600">Čaká</p>
                </div>
              </div>

              <div className="bg-blue-50 p-4 rounded-lg">
                <h4 className="font-medium mb-2">Inštrukcie:</h4>
                <ul className="text-sm text-gray-700 space-y-1">
                  {mockTest.instructions.map((instruction, index) => (
                    <li key={index} className="flex items-start gap-2">
                      <span className="text-blue-500 mt-1">•</span>
                      <span>{instruction}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <div className="flex gap-2">
                <Button>
                  <Eye className="w-4 h-4 mr-2" />
                  Spustiť test
                </Button>
                <Button variant="outline">
                  <Download className="w-4 h-4 mr-2" />
                  Stiahnuť inštrukcie
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {mockTestResults.length > 0 && (
        <Card>
          <CardHeader>
            <h3 className="text-lg font-semibold flex items-center gap-2">
              <Star className="w-5 h-5" />
              Výsledky testov
            </h3>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {mockTestResults.map((result) => (
                <div key={result.id} className="border rounded-lg p-4">
                  <div className="flex justify-between items-start">
                    <div className="space-y-2">
                      <h4 className="font-semibold">{result.testTitle}</h4>
                      <p className="text-sm text-gray-600">
                        Dokončené:{" "}
                        {result.completedAt.toLocaleDateString("sk-SK")}
                      </p>
                      <p className="text-sm text-gray-600">
                        Trvanie: {result.duration} min • {result.correctAnswers}
                        /{result.questions} správnych odpovedí
                      </p>
                    </div>
                    <div className="text-right">
                      <div
                        className={`text-2xl font-bold ${getScoreColor(result.score)}`}
                      >
                        {result.score}%
                      </div>
                      <p className="text-sm text-gray-500">
                        {result.score}/{result.maxScore} bodov
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader>
          <h3 className="text-lg font-semibold flex items-center gap-2">
            <FileText className="w-5 h-5" />
            Dokumenty
          </h3>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <p className="text-sm text-gray-600">
                Nahrané dokumenty ({mockApplication.documents.length})
              </p>
              <Button variant="outline" size="sm">
                <Upload className="w-4 h-4 mr-2" />
                Nahrať súbor
              </Button>
            </div>

            <div className="space-y-2">
              {mockApplication.documents.map((doc) => (
                <div
                  key={doc.id}
                  className="flex items-center justify-between p-3 border rounded-lg"
                >
                  <div className="flex items-center gap-3">
                    <FileText className="w-5 h-5 text-gray-400" />
                    <div>
                      <p className="font-medium">{doc.name}</p>
                      <p className="text-sm text-gray-500">
                        Nahrané: {doc.uploadedAt.toLocaleDateString("sk-SK")}
                      </p>
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm">
                      <Eye className="w-4 h-4" />
                    </Button>
                    <Button variant="outline" size="sm">
                      <Download className="w-4 h-4" />
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <h3 className="text-lg font-semibold flex items-center gap-2">
            <AlertCircle className="w-5 h-5" />
            Notifikácie
          </h3>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {mockNotifications.map((notification) => (
              <div
                key={notification.id}
                className={`flex items-start gap-3 p-3 rounded-lg ${
                  notification.isRead
                    ? "bg-gray-50"
                    : "bg-blue-50 border-l-4 border-blue-500"
                }`}
              >
                {getNotificationIcon(notification.type)}
                <div className="flex-1">
                  <div className="flex justify-between items-start">
                    <h4 className="font-medium">{notification.title}</h4>
                    <span className="text-xs text-gray-500">
                      {notification.date.toLocaleDateString("sk-SK")}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mt-1">
                    {notification.message}
                  </p>
                </div>
                {!notification.isRead && (
                  <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                )}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
